# Table manipulation

from sqlalchemy.orm import Session
from backend.services.database import models

def add_user(db:Session,email,password):
    user = models.User(email=email,password_hash = password)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

(db: Session, user_id, title):
    conversation = models.conversation(
        user_id=user_id
        title=title
    )
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return conversation

"""
INSERT INTO users (email,password_hash) Values(:email,:password)
"""
def get_conversation(db:Session,conversation_id,user_id):
    return(
        db.query(models.Conversation).filter(
            models.Conversation.id == conversation_id,
            models.Conversation.user_id == user_id
        ).first()
    )
"""
SELECT *
from conversations
where id = :conversation_id and user_id = :user_id
"""
def add_message(db:Session,user_id,role,content, conversation_id = None,tokens_used = 0):
