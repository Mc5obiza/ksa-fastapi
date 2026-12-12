from fastapi import APIRouter, HTTPException, Depends
from backend.services.models import FlashCardRequest,FlashCard,FlashCardResponse
from backend.services.flashcard import generate_flashcard
from backend.services.ai import AIServiceError
from backend.services.error import error_to_http
from backend.services.database.db import get_db
from backend.services.database import crud
router = APIRouter(prefix="/flashcard",tags=["Flashcard"])

@router.post("/",response_model=FlashCardResponse)
def flashcard(request:FlashCardRequest):
        topic = request.topic.strip()
        if not topic:
                raise HTTPException(status_code=400,detail="Topic can not be empty")
        try:
                response = generate_flashcard(topic,request.number)
                return response
        except AIServiceError as error:
                raise error_to_http(error)

@router.get("/{deck_id}", response_model=FlashCardResponse)
def get_flashcrd_deck(deck_id: int, db: Session = Depends(get_db)):
        deck = crud.get_flashchard_deck(db, user_id, deck_id)
        if deck is None:
                raise HTTPException(status_code=404, detail="Flashcard deck not found")

        cards = crud.get_flashcards(db, user_id, deck_id)
        flashcards = [
                FlashCard(question=card.question, answer=card.answer)
                for card in cards
        ]
        return FlashCardResponse(TOPIC=deck.title, flashcards=flashcards)
