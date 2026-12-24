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
    print(credentails.credentials)
    payload = decode_access_token(credentails.credentials)
    print(payload)
    if payload is None:
        raise error
    if payload["sub"] is None:
        raise error
    if db.get(models.RevokedToken,payload["jti"]) is not None:
        raise error
    user = db.get(models.User,payload["sub"])
    if user is None:
        raise error
    return user
