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
def get_user_by_mail(db:Session,email):
    return db.query(models.User).filter(models.User.email == email).first()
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

def add_quizz(db:Session,user_id,topic):
    quiz = models.Quiz(
        user_id=user_id,
        topic = topic
    )
    db.add(quiz)
    db.commit()
    db.refresh(quiz)
    return quiz
def get_quizz(db:Session,user_id,quizz_id):
    return db.query(models.Quiz).filter(
        models.Quiz.id == quizz_id,
        models.Quiz.user_id == user_id
    ).first()

def add_question(db:Session,user_id,quizz_id,question,options,correct_index):
    if get_quizz(db,user_id,quizz_id) is None:
        raise LookupError("Quizz not found")
    quizz_question = models.QuizzQuestion(
        quizz_id = quizz_id,
        question=question,
        options=options,
        correct_index=correct_index
    )
    db.add(quizz_question)
    db.commit()
    db.refresh(quizz_question)

def get_quizz_questions(db:Session,user_id,quizz_id):
    return db.query(models.QuizzQuestion).join(models.Quiz).filter(
        models.Quiz.user_id == user_id,
        models.QuizzQuestion.quizz_id == quizz_id
    ).all()

def add_flashcardeck(db:Session,user_id,title):
    deck = models.FlashCardDeck(
        user_id = user_id,
        title = title
    )
    db.add(deck)
    db.commit()
    db.refresh(deck)
    return deck
def get_deck(db:Session,user_id,flashcards_id):
    return db.query(models.FlashCardDeck).filter(
        models.FlashCardDeck.id == flashcards_id,
        models.FlashCardDeck.user_id == user_id
    ).first()

def add_flashcard(db:Session,user_id,flashcards_id,question,answer):
    if get_deck(db,user_id,flashcards_id) is None:
        raise LookupError("Flashcards not found")
    flashcard = models.FlashCard(
        flashcards_id = flashcards_id,
        question = question,
        answer = answer
    )
    db.add(flashcard)
    db.commit()
    db.refresh(flashcard)
    return flashcard

def get_flashcards(db:Session,user_id,flashcards_id):
    return db.query(models.FlashCard).join(models.FlashCardDeck).filter(
        models.FlashCardDeck.user_id == user_id,
        models.FlashCard.flashcards_id == flashcards_id
    ).all()