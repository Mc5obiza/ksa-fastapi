from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials,HTTPBearer
from sqlalchemy.orm import Session
from backend.services.database import models
from backend.services.security import decode_access_token
from backend.services.database.db import get_db

bearer_scheme = HTTPBearer(auto_error=False)

def get_current_user(db:Session = Depends(get_db),
                     credentails : HTTPAuthorizationCredentials | None = Depends(bearer_scheme)):
    error = HTTPException(status_code=401,
                          detail="Could not validate credentails",
                          headers={"WWW-Authenticate":"bearer"})
    if credentails is None:
        raise error
    user_id = decode_access_token(credentails.credentials)
    if user_id is None:
        raise error
    user = db.get(models.User,user_id)
    if user is None:
        raise error
    return user
