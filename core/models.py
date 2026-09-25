from sqlalchemy import Column, Integer, String, Boolean,ForeignKey,DateTime,func,BigInteger,JSON,Text
from sqlalchemy.orm import relationship
from datetime import datetime
from core.database import Base

class User(Base):
    __tablename__="users"

    id=Column(Integer,primary_key=True,index=True)
    telegram_id=Column(BigInteger,unique=True,nullable=False)
    username=Column(String,unique=True,index=True,nullable=True)
    first_name=Column(String,nullable=False)
    last_name=Column(String,nullable=True)
    registered_at = Column(DateTime, server_default=func.now())
    is_active=Column(Boolean,nullable=False)
    profile_data=Column(JSON,default={})

    messages=relationship("Message",back_populates="user", cascade="all, delete-orphan")

class Message(Base):
    __tablename__="messages"

    id=Column(Integer,primary_key=True,index=True)
    user_id=Column(Integer,ForeignKey("users.id"),nullable=False,ondelete="CASCADE")
    role=Column(String,nullable=False)  # "user" or "assistant"
    content=Column(Text,nullable=False)
    created_at=Column(DateTime,server_default=func.now())

    user=relationship("User",back_populates="messages")

class User_States(Base):
    __tablename__="user_states"

    id=Column(Integer,primary_key=True,index=True)
    user_id=Column(Integer,ForeignKey("users.id"),nullable=False)
    state=Column(String,nullable=False)
    data=Column(JSON,nullable=True)
