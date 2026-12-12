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