from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Enum, TIMESTAMP, DECIMAL, func
from sqlalchemy.orm import relationship
from bank.models.db.db import Base, engine, SessionLocal
from datetime import datetime

class User(Base):
    __tablename__ = "users"

    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(50), nullable=False)
    password_hash = Column(String(255), nullable=False)
    balance = Column(DECIMAL(10,2),nullable=False)
    account_id = Column(String(50), primary_key=True, nullable=False)   # ✅ made unique
    created_dt = Column(DateTime, default=datetime.utcnow)

    transactions = relationship("Transaction")
    chat_messages = relationship("ChatMessage")



class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)  # <--- THIS IS THE KEY FIX
    kind = Column(Enum("deposit", "withdraw"), nullable=False)
    amount = Column(DECIMAL(10, 2), nullable=False)
    stamp = Column(TIMESTAMP, server_default=func.now())
    username = Column(String(50), nullable=False)
    account_id =Column(String(50),ForeignKey("users.account_id"), nullable=False)

    users = relationship("User")



class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)  # <--- THIS IS THE KEY FIX
    account_id = Column(String(50), ForeignKey("users.account_id"), nullable=False)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    stamp = Column(TIMESTAMP, server_default=func.now())
    username = Column(String(50), nullable=False)

    users = relationship("User")
