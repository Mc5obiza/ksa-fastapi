from datetime import datetime, timezone
from sqlalchemy import Column, Integer,Text,ForeignKey,DateTime, JSON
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
    quizzes = relationship("Quiz",back_populates="user")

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

class Quiz(Base):
    __tablename__ = "quizzes"

    id = Column(Integer,primary_key=True,index=True,autoincrement=True)
    user_id = Column(Integer,ForeignKey("users.id"),nullable=False,index = True)
    topic = Column(Text,nullable=False)
    created_at = Column(DateTime,default=utcnow)
    user = relationship("User",back_populates="quizzes")
    quizz_questions = relationship("QuizzQuestion",back_populates="quiz")

class QuizzQuestion(Base):
    __tablename__ = "quizz_questions"
    id = Column(Integer,primary_key=True,index=True,autoincrement=True)
    quizz_id = Column(Integer,ForeignKey("quizzes.id"),nullable=False,index = True)
    question = Column(Text,nullable=False)
    options = Column(JSON,nullable=False)
    correct_index = Column(Integer,nullable=False)

    quiz = relationship("Quiz",back_populates="quizz_questions")

class FlashCards(Base):
   __tablename__ = "FlashCard_"
   id = Column(Integer,primary_key=True,index=True,autoincrement=True) 
   user_id = Column(Integer,ForeignKey("users.id"),nullable=False,index = True)
   topic = Column(Text,nullable=False)
   created_at = Column(DateTime,default=utcnow)

   User = relationship("user", back_populates="flashcard_")
   FlashCards = relationship("Flashcard_", back_populates="flashcards")

class FlashCard(Base):
    __tablename__ = "FlashCards" 
    id = Column(Integer,primary_key=True,index=True,autoincrement=True)
    flashcards_id = Column(Integer, ForeignKey("flashcards.id"), nullable=False, index=True)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)

FlashCards = relationship("flashCard_", back_populates="flashcards")