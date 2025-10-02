from  bank.models.models import User,Transaction
from decimal import Decimal
from datetime import datetime
from pydantic import BaseModel
from fastapi import APIRouter,HTTPException,Depends
from passlib.hash import bcrypt
from sqlalchemy.orm import Session
from bank.models.db.db import Base, engine, SessionLocal
from bank.models.db.db import get_db
from fastapi import status
import logging

from bank.utils.jwt_utils import verify_token


router = APIRouter()

# -------- Deposit --------
class TransactionRequest(BaseModel):
    username: str
    amount: Decimal

@router.post("/deposit")
def deposit_amount(data: TransactionRequest, db: Session = Depends(get_db), token_user: str = Depends(verify_token)):
    try:
        if token_user.lower() != data.username.lower():
            raise HTTPException(status_code=403, detail="Unauthorized access")
        
        user = db.query(User).filter(User.username == data.username).first()
        
        user.balance += data.amount
        db.commit()
        
        txn = Transaction(account_id=user.account_id, amount=data.amount, kind="Deposit", stamp=datetime.now(),username=user.username)
        db.add(txn)
        db.commit()
        
        return {"message": f"deposited ₹{data.amount} on {datetime.now()}", "balance": Decimal(user.balance)}
    
    except Exception as e:
        logging.error(f"Deposit failed: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")


# -------- Withdraw --------
@router.post("/withdraw")
def withdraw(data:TransactionRequest, db: Session = Depends(get_db), token_user: str = Depends(verify_token)):
    try:
     user = db.query(User).filter(User.username == data.username).first()

     if token_user.lower() != data.username.lower():
        raise HTTPException(status_code=403, detail="Unauthorized access")

     if data.amount > user.balance:
        raise HTTPException(status_code=400, detail="Insufficient balance")

     user.balance -= data.amount
     txn = Transaction(account_id=user.account_id, kind="withdraw", amount=data.amount,username=user.username)
     db.add(txn)
     db.commit()

     return {"message": f"Withdrew ₹{data.amount} on {datetime.now()}", "balance": Decimal(user.balance)}
    except Exception as e:
        logging.error(f"Withdraw is failed: {e}")
        raise HTTPException(status_code=500  ,detail="Internal server error")



@router.get("/history/{username}")
def showinghistory(username: str,db: Session = Depends(get_db)):
    try: 
     user = db.query(User).filter(User.username == username).first()

     transactionss = db.query(Transaction).filter(Transaction.account_id == user.account_id).order_by(Transaction.stamp.desc()).all()

     history = [
        f"{txn.kind} ₹{txn.amount} on {txn.stamp}"
        for txn in transactionss
     ]
     return {"history": history}
    except Exception as e:
       logging.error(f"History shwon is failed: {e}")
       raise HTTPException(status_code=500  ,detail="Internal server error")