from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.services.database import crud
from backend.services.database.db import get_db
from backend.services.models import LoginRequest,RegisterRequest,UserOut
from backend.services.security import hash_password,check_password

router = APIRouter(prefix="/auth",tags=["Auth"])

@router.post("/register", response_model=UserOut, status_code=201)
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
        raise HTTPException(status_code=409,detail="emil orede rejster")

    return user 


