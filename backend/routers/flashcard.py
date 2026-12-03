from fastapi import APIRouter, HTTPException
from backend.services.models import FlashCardRequest,FlashCard,FlashCardResponse
from backend.services.flashcard import generate_flashcard
from backend.services.ai import AIServiceError
from backend.services.error import error_to_http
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