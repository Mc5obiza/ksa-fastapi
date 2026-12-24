from fastapi import APIRouter,Depends,HTTPException,Request
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from backend.services.dependencies import bearer_scheme,get_current_user
from backend.services.database import crud
from backend.services.database.db import get_db
from backend.services.models import LoginRequest,RegisterRequest,UserOut,TokenResponse
from backend.services.security import hash_password,check_password,create_access_token,decode_access_token
from datetime import datetime,timezone
from backend.services.database import models
from backend.services.rate_limit import enforce
router = APIRouter(prefix="/auth",tags=["Auth"])

@router.post("/register", response_model=TokenResponse, status_code=201)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    email = data.email.lower().strip()
    if crud.get_user_by_mail(db,email) is not None:
        raise HTTPException(status_code=409,detail="Email already exists")
    password_hash = hash_password(data.password)

    try:
        user = crud.add_user(
            db=db,
            email=email,
            password=password_hash
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409,detail="Email already exists")

    return TokenResponse(access_token=create_access_token(user.id)) 

@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest,http_request : Request, db: Session = Depends(get_db)):
    enforce(f"login{http_request.client.host}:{data.email}",5,60)
    user = crud.get_user_by_mail(db=db, email=data.email)

    if user is None or not check_password(data.password, user.password_hash):
        raise HTTPException(
            status_code=401, detail="password or email is incorrect")
    return TokenResponse(access_token=create_access_token(user.id))     

@router.post("/logout")
def logout(
    current_user : models.User = Depends(get_current_user),
    db:Session = Depends(get_db),
    credentials : HTTPAuthorizationCredentials = Depends(bearer_scheme)
):
    payload = decode_access_token(credentials.credentials)
    expires_at = datetime.fromtimestamp(payload["exp"],tz = timezone.utc)
    revoked_token = models.RevokedToken(jti = payload["jti"],expires_at = expires_at)
    db.add(revoked_token)
    db.commit()
    return{"message": "Logged put successfully"}
