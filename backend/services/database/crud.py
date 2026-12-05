# Table manipulation

from sqlalchemy.orm import Session
from backend.services.database import models

def add_user(db:Session,email,password):
    """
    INSERT INTO users (email,password_hash) Values(:email,:password)
    """
    user = models.User(email=email,password_hash = password)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def add_conversation(db: Session, user_id, title):
    """
    INSERT INTO conversation (user_id,title) INTO VALUES(:user_id,:title)
    """
    conversation = models.Conversation(
        user_id=user_id,
        title=title
    )
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return conversation

def get_conversation(db:Session,conversation_id,user_id):
    """
    SELECT *
    from conversations
    where id = :conversation_id and user_id = :user_id
    """
    return(
        db.query(models.Conversation).filter(
            models.Conversation.id == conversation_id,
            models.Conversation.user_id == user_id
        ).first()
    )
def add_message(db:Session,user_id,role,content, conversation_id = None,tokens_used = 0):
    if conversation_id is None:
        conversation = add_conversation(db,user_id,"New Conversation")
    else:
        conversation = get_conversation(db,conversation_id,user_id)
        if conversation is None:
            raise LookupError("Converstion not found")
    message = models.Message(
        conversation_id= conversation.id,
        role = role,
        content=content,
        tokens_used = tokens_used
    )
    db.add(message)
    db.commit()
    db.refresh(message)
    return message

def get_messages(db:Session, conversation_id,user_id):
    """
    SELECT *
    from messages m
    join conversations c
    on m.conversation_id = c.id
    where m.user_id =:user_id and c.id = :conversation_id
    """
    return db.query(models.Message).join(models.Conversation).filter(
        models.Conversation.user_id == user_id,
        models.Conversation.id == conversation_id
    ).order_by(models.Message.id).all()