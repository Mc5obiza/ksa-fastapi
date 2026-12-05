from datetime import datetime, timezone
from sqlalchemy import Column, Integer,Text,ForeignKey,DateTime
from sqlalchemy.orm import relationship
from backend.services.database.db import Base
# Schema defintion
def utcnow():
    return datetime.now(timezone.utc)

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer,primary_key=True,index=True,autoincrement=True)
    email = Column(Text,unique=True,index=True,nullable=False)
    password_hash = Column(Text,nullable=False)
    created_at = Column(DateTime,default=utcnow)
    conversations = relationship('Conversation',back_populates='user')

class Conversation(Base):
    __tablename__ = "conversations"
    id = Column(Integer,primary_key=True,index=True,autoincrement=True)
    user_id = Column(Integer,ForeignKey("users.id"),nullable=False,index=True)
    title = Column(Text,nullable=False)
    created_at = Column(DateTime,default=utcnow)
    updated_at = Column(DateTime,default=utcnow)

    messages = relationship("Message",back_populates="conversation",order_by='Message.id')
    user = relationship("User",back_populates="conversations")
class Message (Base):
    __tablename__= "messages"

    id = Column(Integer,primary_key=True,index=True,autoincrement=True)
    conversation_id = Column (Integer, ForeignKey("conversations.id"), nullable=False, index=True)
    role = Column(Text, nullable=False)
    content = Column(Text,nullable=False)
    created_at = Column(DateTime, default=utcnow)
    tokens_used = Column(Integer,default=0)
    conversation = relationship("Conversation",back_populates="messages")
