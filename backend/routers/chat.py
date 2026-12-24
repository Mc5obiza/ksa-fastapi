import json

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from backend.services import cache
from backend.services.ai import  AIServiceError, stream_response
from backend.services.database import crud, models
from backend.services.database.db import get_db
from backend.services.dependencies import get_current_user
from backend.services.error import error_to_http
from backend.services.models import ChatRequest, ChatResponse

router = APIRouter(prefix="/chat", tags=["Chat"])


def sse(event, data):
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


@router.post("/")
def chat(request: ChatRequest, db: Session = Depends(get_db),
         user: models.User = Depends(get_current_user)):
    message = request.message.strip()
    if not message:
        raise HTTPException(status_code=400, detail="Message can't be empty")

    user_id = user.id
    conversation_id = request.conversation_id
    history = []
    if conversation_id is not None:
        if crud.get_conversation(db, conversation_id, user_id) is None:
            raise HTTPException(status_code=404, detail="Conversation not found")
        history = [{"role": m.role, "content": m.content}
                   for m in crud.get_messages(db, conversation_id, user_id)]
    history.append({"role": "user", "content": message})

    key = cache.make_key("chat", user_id, conversation_id, history)
    cached = cache.cache_get(key)
    chunks = None
    if cached is None:
        try:
            chunks = stream_response(history)
        except AIServiceError as error:
            raise error_to_http(error)

    def events():
        try:
            if cached is None:
                parts, tokens = [], 0
                for chunk in chunks:
                    if "delta" in chunk:
                        parts.append(chunk["delta"])
                        yield sse("token", chunk)
                    else:
                        tokens = chunk["tokens_used"]
                result = {"response": "".join(parts), "tokens_used": tokens}
                cache.cache_set(key, result)
            else:
                result = cached
                yield sse("token", {"delta": result["response"]})

            saved = crud.add_message(db, user_id, "user", message,
                                     conversation_id=conversation_id)
            saved_id = saved.conversation_id
            crud.add_message(db, user_id, "assistant", result["response"],
                             conversation_id=saved_id, tokens_used=result["tokens_used"])
            yield sse("done", {"conversation_id": saved_id, "model": result["model"],
                               "tokens": result["tokens_used"]})
        except AIServiceError as error:
            yield sse("error", {"kind": error.kind, "detail": error.message})
        finally:
            db.close()

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "X-Cache": "MISS" if cached is None else "HIT",
        },
    )


@router.get("/{conversation_id}/messages")
def get_conversation(conversation_id: int, db: Session = Depends(get_db),
                     user: models.User = Depends(get_current_user)):
    if crud.get_conversation(db, conversation_id, user.id) is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return [ChatResponse(msg=m.content, tokens=m.tokens_used, model=MODEL)
            for m in crud.get_messages(db, conversation_id, user.id)]
