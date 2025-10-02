from  bank.models.models import User,Transaction
from datetime import datetime
from pydantic import BaseModel,EmailStr
from fastapi import APIRouter,HTTPException,Depends
from passlib.hash import bcrypt
from decimal import Decimal
from sqlalchemy.orm import Session
from bank.models.db.db import get_db

from bank.utils.jwt_utils import create_access_token
from datetime import timedelta


router = APIRouter()

# -------- Signup --------
class SignupRequest(BaseModel):
    username: str
    password: str
    email: EmailStr

@router.post("/signup")
def signup(data: SignupRequest, db: Session = Depends(get_db)):
    try:
    # check if username exists
     users=db.query(User).filter(User.username == data.username).first()
    
     if users:
      raise HTTPException(status_code=400, detail="Username already exists")
    
     users_email=db.query(User).filter(data.email==User.email).first()
     if users_email:
       raise HTTPException(status_code=400, detail="User email already exists")
     
     else:

      #timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
      created_dt = datetime.utcnow()

      user = User(
        username=data.username,
        email=data.email,
        password_hash=bcrypt.hash(data.password),
        account_id=f"ACC{len(db.query(User).all())+1:03d}",
        balance=1000.0,
        created_dt=created_dt
        #id=f"ID{len(db.query(User).all())+79:03d}"
      )

      db.add(user)
      db.commit()
      db.refresh(user)

      user=db.query(User).filter(User.username==data.username).first()
      trans = Transaction(
        username=user.username,
        kind="deposit",
        amount=user.balance,
        account_id=user.account_id
      )
      db.add(trans)
      db.commit()
      db.refresh(user)
     
      return {"message": "f User '{data.username}' registered successfully"}
    except Exception as e:
       raise HTTPException(status_code=500  ,detail="Internal server error")
     


# -------- Login --------
class LoginRequest(BaseModel):
    username: str
    password: str

@router.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
   try:
     user = db.query(User).filter(User.username == data.username).first()
     if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
     if not bcrypt.verify(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid Credentials")
    
     else:
      access_token = create_access_token(data={"sub": user.username},expires_delta=timedelta(minutes=30))

      return {
            "access_token": access_token,
            "message":"Logined successfully {username}",
            "username": user.username
        }

   except Exception as e:
       raise HTTPException(status_code=500  ,detail="Internal server error") 
