# main.py
from fastapi import FastAPI,HTTPException,Request,Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from abc import ABC, abstractmethod
from datetime import datetime
import re 
import google.generativeai as genai

genai.configure(api_key="AIzaSyBhTg4fR8mv7q2_LpVVPDAEygZ3UVV_GlY")
#model=genai.GenerativeModel(model_name="gemini-2.5-pro")
model=genai.GenerativeModel(model_name="gemini-1.5-flash")

app = FastAPI()

dict01={};

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Limit to http://localhost:3000 in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],

)

'''
Argument	            Meaning
allow_origins=["*"]	    Allow any domain to access this backend (use caution in production!)
allow_credentials=True	Allow cookies, authentication headers (like JWT tokens)
allow_methods=["*"]	    Allow all HTTP methods: GET, POST, PUT, DELETE, etc.
allow_headers=["*"]	    Allow all headers (like Content-Type, Authorization, etc.)
'''

# -------- Abstract Class --------
class AbstractClassed(ABC):
    @abstractmethod
    def defifun(self):
        pass

# -------- Concrete Class that Implements Policy --------
class PolicyGenerator(AbstractClassed):
    def defifun(self):
        X = str(365) + " days working"
        Bank_Policy = f''' 
XYZ BANK - POLICY
Live worry free with comprehensive insurance plans.
We work hard to provide the best to our families so that they lead happy and comfortable lives. Certain events like unfortunate death of earning member, critical illness, medical emergencies, accidents, natural and man made calamities etc. can adversely affect our family's well being and finances.
The insurance plans provide you protection from life's uncertainties and avenues to save for your long term financial goals. Buy these products online at your convenience and secure the future of your family today! And finally Bank will be working all the {X}
'''
        return Bank_Policy

# -------- Routes --------

@app.get("/")
def home():
    return {"message": "FastAPI backend is running!"}

@app.get("/policy")
def get_policy():
    print("Policy requested, delaying response...")
  #  await asyncio.sleep(5)
    policy = PolicyGenerator().defifun()
    return {"policy": policy}

# -------- Login --------
class LoginRequest(BaseModel):
    username: str
    password: str

@app.post("/login")
def login(data: LoginRequest):

    if not data.username and not data.password:
     raise HTTPException(status_code=400, detail="Username and password required, hence both fields are null")
    
    if  data.password=='':
     raise HTTPException(status_code=400, detail="password is null")
    
    if data.username=='':
        raise HTTPException(status_code=400,detail="Username is null")    
    
    pattern = re.compile(r'^(?=.*[0-9])(?=.*[!@#$%^&*])[A-Za-z\d!@#$%^&*]{6,}$')
    if not pattern.match(data.password):
        raise HTTPException( status_code=422, detail="Password must be at least 6 characters, include at least one digit and one special character.")
    
    if data.username not in dict01:
        raise HTTPException(status_code=404,detail=f"The username is didn't valid/exist")    
    elif dict01[data.username]['password'] !=data.password:
        raise HTTPException(status_code=401,detail=f"The password is incorrect");
    
    if data.username in dict01:
        Y=dict01[data.username]['password']
        if Y==data.password:
            return {"message":"Login Successfully"}

     

# -------- Signup --------
class SignupRequest(BaseModel):
    username: str
    password: str
    email: str

@app.post("/signup")
def signup(data: SignupRequest):
    if not data.username or not data.email or not data.password:
        raise HTTPException(status_code=400, detail="All fields required")
    if(data.username in dict01):
        return {"message":f'The username {data.username} is already existed'}

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    initial_balance=1000
    dict01[data.username]={
        "email":data.email,
        "password":data.password,
        "balance": initial_balance,  # Default balance
        "account_id": f"ACC{len(dict01)+1:03d}",  # Unique account ID
        "history": [f"As first initial balance is: {initial_balance} on {timestamp}"] , # Transaction history
        "TimeStamp":timestamp,
        "withdrew":[],
        "storeb":[]
    }
    
    print(dict01)
    return {"message": f"User '{data.username}' registered successfully!"}  

'''
Concept	Explanation
from pydantic import BaseModel -	Imports a class for defining data models with validation
BaseModel -	Used to define the structure of JSON data expected in API requests
CORSMiddleware	- Enables cross-origin requests so your frontend can access your backend
add_middleware(...)	- Configures how and which domains/methods/headers are allowed to access your API
'''

@app.get("/dashboard/{username}")
def get_dashboard(username:str):
    user = dict01.get(username)
   # user["storeb"]=user["balance"]  #user store balance track as initial 1000
    user["storeb"].append(float(user["balance"]))
    print(user)
    return {
        "username":username,
        "email": user["email"],
        "balance": user["balance"],
        "account_id": user["account_id"],
        "Registered_date":user["TimeStamp"]
    }

@app.get("/history/{username}")
def get_history(username:str):
    user = dict01.get(username)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {"history": user["history"]} 
     


class TransactionRequest(BaseModel):
    username: str
    amount: float

@app.post("/deposit")
def deposit(data: TransactionRequest):
    user = dict01.get(data.username)
    user["balance"] += data.amount
    timee=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    user["history"].append(f"Deposited ₹{data.amount} on {timee}")
    user["storeb"].append(float(user["balance"]))
    return {"message": f"Deposited ₹{data.amount} , Your New balance is: {user['balance']}","balancee":user['balance']}


@app.post("/withdraw")
def withdraw(data: TransactionRequest):
    user = dict01.get(data.username)
    if data.amount > user["balance"]:
        raise HTTPException(status_code=400, detail="Insufficient balance")

    user["balance"] -= data.amount
    timee=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    user["history"].append(f"Withdrew ₹{data.amount} on {timee}")
    user["withdrew"].append(f"{data.amount}")
    user["storeb"].append(float(user["balance"]))
    return {"message": f"Withdrew ₹{data.amount} , Your New balance is:{user['balance']}","balancee":user['balance']}


class ChatAssistant(BaseModel):
    username:str
    questions:str
@app.post("/ChatBot")
def chatbot(d: ChatAssistant):
    G=dict01.get(d.username)
   # full_history = G["history"]
    full_history = G.get("history", [])
    last_transactions = full_history[-1] if full_history else ["No Transactions has been made so far"]
    last_five = full_history[-5:] if full_history else ["No Transactions has been made so far"]

    SS1= "Yes" if 4000 in G["history"] else "No"

    above_4000=""
    for i in G["history"]:
        if i>str(4000):
            above_4000="Yes",
        else:
            above_4000="No"  

    i_balance = None
    if G["history"]:
     first_entry = G["history"][0]
    # Extract number using regex
    import re
    match = re.search(r"₹(\d+)", first_entry)
    if match:
        i_balance = int(match.group(1))
    else:
        i_balance = G["balance"]  # fallback

    if len(G["storeb"]) > 2:
     prev_entry = G["storeb"][-3]
    else:
     prev_entry = "No previous transaction available"
    
    
    
    prompt=f'''You are **XYZ Bank ChatBot**, a helpful banking assistant. You only answer questions related to XYZ Bank user accounts, transactions, and policy. Any question outside this scope must be rejected politely.

    General Instructions For Chatbot;
    -As per the user current dashboard you need to reply them with proper short & summary crispy answers.
    -if user ask any mathematical calculations then answer 'Invalid Question irrelavent to bank, Here Ask only XYZ bank details only'.
    -If the question is irrelevant or mentions another bank (ICICI, City Union, etc.), reply exactly: 'Your question is irrelevant. Please ask only XYZ Bank related queries'
    -Bank Policy details:{PolicyGenerator().defifun()}.
    -if user question is related to `what is your name` then answer "My name is : **XYZ Bank ChatBot** I am here to help you with your banking queries".
    -And if below questions like asked then refer the current dashbaord user details like username, registered date,email-id,bank balance and provide the details also  he/she like ->'username' from xyz bank registed member etc..
     Example:
      Question:who is prabhu? 
      Question:detalis of prabhu? 
      Question:what is my name? 
      Question:who is prabhu?
       NOTE: For the above question pick the details from current user dashbaord and show the answer correctly
    -For calculation percentage: Calculate the user deposited amount percentage and withdrew amount percentage separately and answer accordingly. 
    
    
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
      
    Below are the current dashboard users details.
    username:{[d.username]},

    email:{G["email"]},

    balance:{G["balance"]},

    Registered_date:{G["TimeStamp"]}.
    Started_date:{G["TimeStamp"]}.
    Owning_date from:{G["TimeStamp"]},

    history:{G["history"]} -> if no transactions has made and if the question is about 'history or transaction' keyword contains just say 'No Transactions has made so far'.
    Show the answers with timestamp if question asked normally like keyword contains history or transaction.
    if in question they mention like 'show only the transaction or history' then show the transactions alone without date and timestamp.
    if in question the keyword contains 'with date' then show the details with date alone without timestamp.
    if in question the keyword contains 'with Time' then show the details with date and timestamp.
    if in question the keyword contains last,past,previous,recent transactions or history then generate your own words accordingly with question keyword that last/past/previous/recent the one transaction or history is ->{last_transactions}
    if in question the keyword conatins with last 5,past 2,previous 4,recent all transactions or history then generate with your own words accordingly with the count of transactions available-> {last_five}.,

    'initial balance','starting balance','first balance'  then show ->{i_balance}.

    if the question ask like 'previous','last','past' balance then show -> {prev_entry}.
    Example:
    Question: What is my previous balance?
    Answer: Your previous balance is -> {prev_entry} and now the current balance is {G["balance"]}.

    
    Here you need to dynamically response for the amount given -> when the user question raise `Deposited 4000? rupees?` just answer yes or no -> {SS1}
    Here you need to dynamically response for the amount given  -> when the user question raise `Withdrew 4000? rupees?` just answer yes or no -> {SS1}
     
    You need to check whether user deposited more or less than the amount user asked in the question.
    Example:
    Scenrio: User deposited  as 2000 rupees of amount

    Question: Whether I have deposit more than 4000 rupees?
    Answer: No, you have't deposited more than 4000 rupees of amount

    Question: Whether I have deposit less than 4000 rupees?
    Answer: Yes, you have deposited less than 4000 rupees of amount.
    (or No, you haven’t deposited more than 4000 rupees yet)
     NOTE: Reference Data (for dynamic check): {above_4000}
     
    You need to check whether user withdrew more or less than the amount user asked in the question.
    Example:
    Scenrio: User withdrew as 1000 rupees of amount

    Question: Whether I have withdrew more than 2000 rupees?
    Answer: No, you have't withdrawn more than 2000 rupees

    Question: Whether I have withdrew less than 4000 rupees?
    Answer: Yes, you have withdrew less than 4000 rupees of amount.
    (or No, you haven’t withdrawn more than 2000 rupees yet)
     NOTE: Reference Data (for dynamic check): {G["withdrew"]},

    account_number:{G["account_id"]}

    User's Question : {d.questions}
    '''
    try:
     responsee=model.generate_content(prompt)
     answer=responsee.text.strip()
     if(responsee.text):
      return {"response":answer}
     else:
      return {"response":"Sorry, I Couldn't generate a response"}
    except Exception as e:
        raise HTTPException (status_code=500, detail=f"Ai Error : {str(e)}")
    


#uvicorn main:app --reload --port 5000

