from fastapi import APIRouter,HTTPException,Depends,Response
from sqlalchemy.orm import Session
from backend.services.models import QuizzRequest, QuizzResponse,Question
from backend.services.ai import AIServiceError
from backend.services.error import error_to_http
from backend.services.quizz import generate_quizz
from backend.services.database.db import get_db
from backend.services.database import crud
from backend.services.dependencies import get_current_user
from backend.services import cache
router = APIRouter(prefix="/quizz",tags=["Quizz"])

@router.post('/',response_model=QuizzResponse)
async def quizz(request:QuizzRequest,http_response : Response,db:Session = Depends(get_db), current_user = Depends(get_current_user)):
    topic = request.topic.strip()
    if not topic:
        raise HTTPException(status_code=400,detail="Topic can not be empty")
    try:
        key = cache.make_key("quiz",topic,request.number_options,request.number_questions)
        cached = cache.cache_get(key)
        print(key,cached)
        if cached is not None:
            response = QuizzResponse(**cached)
            http_response.headers["X_Cache"] ="HIT"
        else:
            response = await generate_quizz(topic,request.number_questions,request.number_options)
            print(response.model_dump())
            cache.cache_set(key,response.model_dump())
            http_response.headers["X-Cache"] = "MISS"
            quiz = crud.add_quizz(db,current_user.id,topic)
            for question in response.questions:
                crud.add_question(db,current_user.id,quiz.id,question.question,question.options,question.correct)
        return response
    except AIServiceError as error:
        raise error_to_http(error)

@router.get("/{quizz_id}")
def get_quizz(quizz_id,db:Session = Depends(get_db), current_user = Depends(get_current_user)):
    if crud.get_quizz(db,current_user,quizz_id) is None:
        raise HTTPException(status_code=404,detail="Quiz not found")
    quiz = crud.get_quizz(db,current_user,quizz_id) 
    quizzees = crud.get_quizz_questions(db,current_user,quizz_id)
    questions = [
        Question(
            question=quizz.question,
            options=quizz.options,
            correct=quizz.correct_index
        ) for quizz in quizzees
    ]
    result= QuizzResponse(
        topic=quiz.topic,
        questions=questions
    )
    return result
    