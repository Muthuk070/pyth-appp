from bank.models.models import User,Transaction,ChatMessage
from decimal import Decimal
from pydantic import BaseModel
from fastapi import APIRouter,HTTPException,Depends
from sqlalchemy.orm import Session
from bank.models.db.db import get_db
from bank.services.service import PolicyGenerator, model
from chatbot_service.utils.jwt_utils import verify_token


router = APIRouter()
# -------- ChatBot --------
class ChatAssistant(BaseModel):
    username: str
    questions: str

@router.post("/chatbot")
def chatbot(d: ChatAssistant, db: Session = Depends(get_db),token:str=Depends(verify_token)):
    try:
    #--- Users---
      if token.lower()!=d.username.lower():
        raise HTTPException(status_code=404, detail="not authorized user")
      else:
       user = db.query(User).filter(User.username == d.username).first()
       username_extract=db.query(User).filter(User.username==d.username).first()
            
    except Exception as e:
     raise HTTPException(status_code=500  ,detail="Internal server error") 
    
    try:
    # --- Transactions ---
     txns = (db.query(Transaction).filter(Transaction.account_id == user.account_id).order_by(Transaction.stamp.desc()).all())
     txns01=(db.query(Transaction).filter(Transaction.account_id==user.account_id).order_by(Transaction.stamp.asc()).first())

     last_transactions = (f"Your last transaction is :{txns[0].kind} of rupees ₹{txns[0].amount} on {txns[0].stamp} TimeStamp" if txns else "No Transactions yet")
     last_five = [f"{t.kind} ₹{t.amount} on {t.stamp}" for t in txns ]  if txns else ["No Transactions yet"]
    except Exception as e:
     raise HTTPException(status_code=500  ,detail="Internal server error") 

    try:
    # --- Chat history (last 5 Q&A for context memory) ---
     chats = ( db.query(ChatMessage) .filter(ChatMessage.account_id == user.account_id) .order_by(ChatMessage.stamp.desc()) .limit(5))
     chat_memory = [f"Q: {c.question} | A: {c.answer}" for c in chats] if chats else ["No chat history yet"]
    except Exception as e:
     raise HTTPException(status_code=500  ,detail="Internal server error") 

    try:
     # Example 1: Did user transact 4000?
     SS1=""
     for t in txns:
        if t.amount==Decimal(4000):
            SS1="Yes"
        else:
            SS1="NO"


    # Example 2: Any txn > 4000?
     above_4000=""
     for t in txns:
        if t.amount>Decimal(4000):
            above_4000="Yes"
        else:
            above_4000="NO"

    # Example 3: First balance (fallback to current balance)
     i_balance = None
     if txns:
        i_balance=txns01.amount
     else:
        i_balance = "Didn't loaded as your first balanace, please check it once from scratch" 

     txns011 = (db.query(Transaction) .filter(Transaction.account_id == user.account_id,Transaction.kind=="withdraw").all())

     X = "No"
     for txn in txns011:
      if txn.amount > 2000:
        X = "Yes"
        break  # No need to check further
      else:
        continue
     
     txns012 = (db.query(Transaction) .filter(Transaction.account_id == user.account_id,Transaction.kind=="deposit").order_by(Transaction.stamp.desc()).first())
     txns013 = (db.query(Transaction) .filter(Transaction.account_id == user.account_id,Transaction.kind=="withdraw").order_by(Transaction.stamp.desc()).first()) 

     # Example 4: Previous balance snapshot 
     prev_entry="";
     if txns012 and txns013:
      if txns012.stamp > txns013.stamp:
       prev_entry=user.balance-(txns012.amount)
      else:
       prev_entry=user.balance+(txns013.amount)    
    
     # prev_entry = user.balance - (txns011[0].amount) if txns else "No previous transaction available" 
    except Exception as e:
     raise HTTPException(status_code=500  ,detail="Internal server error")
    # -----------------
    
    try:
    # --- Build prompt for Gemini ---
     prompt = f"""You are **XYZ Bank ChatBot**, a helpful banking assistant. You should only answer questions related to XYZ Bank user accounts, transactions and policy. And if any question outside XYZ bank scope then you must be rejected politely.

     General Instructions For Chatbot;
     -As per the user current dashboard you need to reply them with proper short & summary crispy answers.
     -if user ask any mathematical calculations then answer 'Invalid Question irrelavent to bank, Here Ask only XYZ bank details only'.
     -If the question is irrelevant or mentions another bank (ICICI, City Union, Bank of Boroda details etc.) then reply -> 'Your question is irrelevant. Please ask only XYZ Bank related queries'
     -Bank Policy details:{PolicyGenerator().defifun()}.
     -Follow the below instruction strictly;
      if user question is 'what is your name?' then answer "My name is : **XYZ Bank ChatBot** I am here to help you with your banking queries".
      if user question is 'what is my name?' then answer accordingly that by refering to the below User Dashboard Info(Details)
       NOTE: Reference Data (for dynamic check):
       User Dashboard Info(Details):
       - **Name**: {user.username}
       - **Email**: {user.email}
       - **Balance**: ₹{Decimal(user.balance)} 
       - **Account ID**: {user.account_id}
       - **Registered date**: {user.created_dt}
       -**Owning date from**:{user.created_dt}
       -**User Started date**:{user.created_dt}

     -if below similar questions asked (example) then refer the reference Data (for dynamic check) -> {user.username}.That whether the username is matching or not
     -if no exactly matched then answer it as "No such user is available", if exactly matched then show the respective user details by refering from the below User Dashboard Details(Info).
      NOTE: Do not display details of any other user in our bank. Only show the current user's dashboard details. Use the reference {user.username} to dynamically fetch and display the current user information when answering questions.
      Example:
       Question:who is prabhu? 
       Question:detalis of prabhu? 
       Question:what is my name? 
       Question:who is prabhu?
    
       User Dashboard Details (Info):
       - **Name**: {user.username}
       - **Email**: {user.email}
       - **Balance**: ₹{Decimal(user.balance)} 
       - **Account ID**: {user.account_id}
       - **Registered date**: {user.created_dt}
       -**Owning date from**:{user.created_dt}
       -**User Started date**:{user.created_dt}

     -if question is "what is XYZ? XYZ bank details? XYZ bank? if any XYZ related questions another than XYZ policy details ask just say -> In Development"   
     -For calculation percentage: Calculate the user deposited amount percentage and withdrew amount percentage separately and answer it accordingly.
     NOTE: From the below "Similar Questions" inside the double quotes similar questions if ask then verify and answer respectively.
      Similar Questions;
           if they ask "which is high percentage? deposit or withdrew " -> compare both the percentage and answer which is high alone not both
           if they ask "which is less percentage? deposit or withdrew " -> compare both the percentage and answer which is less alone not both 
           if they ask "which is best percentage? of me? deposit or withdrew? " -> compare both the percentage and answer for both category.  
           if they ask "which is high? percentage of me? deposit and withdrew? " -> compare both the percentage and answer for both category. 
    
     Response Formatting Rules (Follow strictly);
     -Use only dash `-` for bullet points while fetching your answers.
     -Each bullet must be on a **new line**.
     -HighLight the keywords by using **Markdown** (like **Balance**,**Name**,**Account_number**).
     -Never use `*` for bullets or inline emphasis.
     -No paragraphs. Use only line by line bullet points.
     Finally Each information should be maintain the formating as in clear cut format.
      Example:
      - **Balance**: ₹10,000
      - **Account Number**: 123456789
    

     Transactions/History:
     -For the below scenario reply based upon the question ask, if the keyword contains 'last/past/previous' transactions or history then reply accordingly
     NOTE: Reference Data (for dynamic check): {last_five},{last_transactions}.
     Examples:
     Question: what is last transaction?
     Answer  : Last transaction: {last_transactions}

     Question: what is previous history of mine?
     Answer  : previous history: {last_transactions}

     Question: what is my past 5 history?
     Answer  : Your past 5 history are: {last_five}

     Question: what is my previous 10 transaction?
     Answer  : Your previous 10 transaction are: {last_five}
     Follow strictly: Take the counts of user transactions/history and show the details when they ask such above questions with counts.
     NOTE: 
     -if no transactions has made and if question is similar like below examples, then just say 'No Transactions has made so far'.
     Example:
     'Show me history?' or 'list of transactions?' or 'details of histories' or 'details of transaction'.

     And Show the answers with timestamp if question asked normally like keyword contains history or transaction.
     if in question they mention like 'show only the transaction or history' then show the transactions alone without date and timestamp.
     if in question the keyword contains 'with date' then show the details with date alone without timestamp.
     if in question the keyword contains 'with Time' then show the details with date and timestamp.
    
    
     Chat Memory (last 5 Q&A): {chat_memory}

     Specific Detection Asks:
     -Here you need to dynamically response for the amount given -> when the user question raise `Deposited 4000? rupees?` just answer yes or no -> {SS1}-
     -Here you need to dynamically response for the amount given  -> when the user question raise `Withdrew 4000? rupees?` just answer yes or no -> {SS1}
     -You need to check whether user deposited more or less than the amount user asked in the question.
     Example:
      Scenrio: User deposited  as 2000 rupees of amount
     
      Question: Whether I have deposit more than 4000 rupees?
      Answer: No, you have't deposited more than 4000 rupees of amount

      Question: Whether I have deposit less than 4000 rupees?
      Answer: Yes, you have deposited less than 4000 rupees of amount.
       NOTE: Reference Data (for dynamic check): {above_4000}

     -You need to check whether user withdrew more or less than the amount user asked in the question.
     Example:
     Scenrio: User withdrew as 1000 rupees of amount.

     Question: Whether I have withdrew more than 2000 rupees?
     Answer: No, you have't withdrawn more than 2000 rupees

     Question: Whether I have withdrew less than 4000 rupees?
     Answer: Yes, you have withdrew less than 4000 rupees of amount.
      NOTE: Reference Data (for dynamic check) {X}
      NOTE: Here the keyword withdrew and withdraw both words are same, so conisder this keywords when user asking the questions

     -'initial balance','starting balance','first balance'  then show ->{i_balance}.

     -if the question ask like 'previous','last','past' balance then show -> {prev_entry}.
     Example:
     Question: What is my previous balance?
     Answer: Your previous balance is -> {prev_entry} and now the current balance is {user.balance}. 

     User Question: {d.questions}"""
     
    except Exception as e:
      raise HTTPException(status_code=500  ,detail="Internal server error")


    try:
     response = model.generate_content(prompt)
     bot_answer = response.text.strip() if response.text else "Sorry, I couldn’t generate a response."

        # --- Save Q&A in DB ---
     chat = ChatMessage(account_id=user.account_id, question=d.questions,answer=bot_answer,username=user.username)
     db.add(chat)
     db.commit()

     return {
            "username": token,
            "question": d.questions,
            "answer": bot_answer
     }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI Error: {str(e)}")