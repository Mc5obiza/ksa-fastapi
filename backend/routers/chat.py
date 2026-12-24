from fastapi import APIRouter,HTTPException,Depends
from backend.services.models import ChatRequest,ChatResponse
from sqlalchemy.orm import Session
from backend.services.ai import get_response,AIServiceError
from backend.services.database.db import get_db
from backend.services.database import crud,models
from backend.services.error import error_to_http
from backend.services.dependencies import get_current_user
from backend.services import cache
from fastapi import Response
router = APIRouter(prefix="/chat",tags=["Chat"])
@router.post('/',response_model=ChatResponse)
async def chat(request:ChatRequest, http_response:Response, db : Session = Depends(get_db),
         user : models.User = Depends(get_current_user)):
    clean_msg = request.message.strip()
    history = []
    if request.conversation_id is not None:
        history = [{"role":m.role,"content":m.content} for m in crud.get_messages(db,request.conversation_id,user.id)]
    if not clean_msg:
        raise HTTPException(status_code=400,detail="Message can t be empty")
    try:
        history.append({
            "role":"user",
            "content":clean_msg
        })
        key = cache.make_key("chat", user.id, request.conversation_id, history)
        cached = cache.cache_get(key)

        if cached is not None:
            Response = cached
            http_response.headers["x-cache"] = "HIT"
        else:
             Response = await get_response(history)
             cache.cache_set(key, Response)
             http_response.headers["x-cache"] = "MISS"
        message = crud.add_message(db,user.id,"user",clean_msg,conversation_id=request.conversation_id)
        crud.add_message(db,user.id,"assistant",response["response"],conversation_id=message.conversation_id,tokens_used=response["tokens_used"])
        return ChatResponse(
            msg = response["response"],
            model=response["model"],
            tokens=response["tokens_used"]
        )
    except AIServiceError as error:
        raise error_to_http(error)

@router.get("/{conversation_id}/messages")
def get_conversation(conversation_id,db:Session = Depends(get_db),
                     user : models.User = Depends(get_current_user)):
    if crud.get_conversation(db,conversation_id,user.id) is None:
        raise HTTPException(status_code=404,detail="Convesation id is not found")
    messages = crud.get_messages(db,conversation_id,user.id)
    result = [ChatResponse(
        msg=m.content,
        tokens=m.tokens_used,
        model = "Nvidia model"
    ) for m in messages]
    return result