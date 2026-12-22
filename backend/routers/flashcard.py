from fastapi import APIRouter, HTTPException, Depends, Response
from backend.services.models import FlashCardRequest,FlashCard,FlashCardResponse
from backend.services.flashcard import generate_flashcard
from backend.services.ai import AIServiceError
from backend.services.error import error_to_http
from backend.services.database.db import get_db
from backend.services.database import crud
from sqlalchemy.orm import Session
from backend.services.dependencies import get_current_user
from backend.services import cache 

router = APIRouter(prefix="/flashcard",tags=["Flashcard"])

@router.post("/",response_model=FlashCardResponse)
def flashcard(request:FlashCardRequest, http_response :Response, db:Session = Depends(get_db), current_user = Depends(get_current_user)):
        topic = request.topic.strip()
        if not topic:
                raise HTTPException(status_code=400,detail="Topic can not be empty")
        try:
                key = cache.make_key("flashcard", topic, 0, request.number)
                cached = cache.cache_get(key)
                print(key,cached)
                if cached is not None:
                 response = FlashCardResponse(**cached)
                 ##################################
                 http_response.headers["X-Cache"] = "HIT"

                else:
                 response = generate_flashcard(topic, request.number)
                 print(response.model_dump())
                 cache.cache_set(key, response.model_dump())
                 #######################################################
                 http_response.headers["X-Cache"] = "MISS"
                 deck = crud.add_flashcardeck(db,current_user.id, topic)
                 for flashcard in response.flashcards:
                        crud.add_flashcard(db,current_user.id,deck.id,flashcard.question,flashcard.answer)
                return response
        except AIServiceError as error:
                raise error_to_http(error)


@router.get("/{deck_id}", response_model=FlashCardResponse)
def get_flashcrd_deck(deck_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
        deck = crud.get_deck(db, current_user.id, deck_id)
        if deck is None:
                raise HTTPException(status_code=404, detail="Flashcard deck not found")
        
        cards = crud.get_flashcards(db, current_user.id, deck_id)
        flashcards = [
                FlashCard(question=card.question, answer=card.answer)
                for card in cards
        ]
        return FlashCardResponse(topic=deck.title, flashcards=flashcards)
