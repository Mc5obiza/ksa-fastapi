from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.services.database import crud
from backend.services.database.db import get_db
from backend.services.models import LoginRequest,RegisterRequest,UserOut
from backend.services.security import hash_password,check_password

router = APIRouter(prefix="/auth",tags=["Auth"])

@router.post("/register",response_model=UserOut)
def register():

@router.post("/register", response_model=, status_code=201)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    password_hash = hash_password(data.password)

    try:
        user = crud.create_user(
            db=db,
            email=data.email,
            password_hash=password_hash,
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409,detail="emil orede rejster")

    return user 
