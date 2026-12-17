import bcrypt
from dotenv import load_dotenv
import os
import jwt
from datetime import datetime, timedelta,timezone
from uuid import uuid4
load_dotenv()
secret = os.getenv('SECRET')
if not secret:
    raise ValueError("No SECRET provided")
def hash_password(password:str):
    return bcrypt.hashpw(password.encode(),bcrypt.gensalt()).decode()


def check_password(password:str,password_hash:str):
    try:
        return bcrypt.checkpw(password.encode(),password_hash.encode())
    except ValueError:
        return False

def create_access_token(user_id,expires_minutes=60):
    payload = {
        "jti":uuid4().hex,
        "sub":str(user_id),
        "exp":datetime.now(timezone.utc) + timedelta(minutes=expires_minutes)
    }
    return jwt.encode(payload,secret,algorithm="HS256")

def decode_access_token(token):
    try:
        payload = jwt.decode(token,secret,algorithms=["HS256"])
        payload["sub"] = int(payload["sub"])
        if "jti" not in payload:
            return None
        return payload
    except (jwt.PyJWTError,KeyError,ValueError):
        return None