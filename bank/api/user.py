from  bank.models.models import User,ChatMessage,Transaction
from decimal import Decimal
from fastapi import APIRouter,HTTPException,Depends
from sqlalchemy.orm import Session
from bank.models.db.db import Base, engine, SessionLocal
from bank.models.db.db import get_db
from passlib.hash import bcrypt
from pydantic import BaseModel
import logging

from bank.utils.jwt_utils import verify_token


router = APIRouter()
# -------- Dashboard --------
@router.get("/dashboard/{username}")
def get_dashboard(username: str, db: Session = Depends(get_db), token_user: str = Depends(verify_token)):
    try:
     if token_user.lower() != username.lower():
        raise HTTPException(status_code=403, detail="Access denied")

     user = db.query(User).filter(User.username == username).first()
     if not user:
        raise HTTPException(status_code=404, detail="User not found")

     return {
        "username": user.username,
        "email": user.email,
        "balance": Decimal(user.balance),
        "account_id": user.account_id,
        "Registered_date": user.created_dt
     }
    except Exception as e:
        logging.error(f"Dashboard shown is failed: {e}")
        raise HTTPException(status_code=500  ,detail="Internal server error")


@router.delete("/dashboard/{username}")
def del_accountt(username : str , db:Session =Depends(get_db),token_user:str=Depends(verify_token)):
      try:
          if token_user.lower()!=username.lower():
               raise HTTPException(status_code=403, detail="Access denied")
          
          user=db.query(User).filter(User.username==username).first()

          if user is None:
               raise HTTPException(status_code=404, detail="User not found")
          
          chatmes=db.query(ChatMessage).filter(user.account_id==ChatMessage.account_id).all()
          for c1 in chatmes:
               db.delete(c1)
          trans=db.query(Transaction).filter(user.account_id==Transaction.account_id).all()
          for t1 in trans:
            db.delete(t1)
        
          db.delete(user)
          db.commit()
          

          return {"message": f"Hello {username}, all your data has been deleted successfully."}

      except Exception as e:
           logging.error(f"Delete is failed: {e}")
           raise HTTPException(status_code=500, detail="Internal Server Error")
      

class UpdateRequest(BaseModel):
    email: str
    password: str | None = None   # optional

@router.put("/UpdateDashboard_Details/{username}")
def UpdateDashboard_Details(username: str,request: UpdateRequest,db: Session = Depends(get_db),token: str = Depends(verify_token)):
    try:
        # Only allow update if token matches the username in the path
        if token.lower() != username.lower():
            raise HTTPException(status_code=403, detail="Access denied")
        
        user = db.query(User).filter(User.username == username).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Update fields
        user.email = request.email
        if request.password:
            user.password_hash = bcrypt.hash(request.password)

        db.commit()
        db.refresh(user)

        return {
            "message": "User updated successfully",
            "username": user.username,
            "email": user.email
        }

    except Exception as e:
        logging.error(f"Update failed: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")

