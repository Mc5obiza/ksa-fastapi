import bcrypt

def hash_password(password:str):
    return bcrypt.hashpw(password.encode(),bcrypt.gensalt()).decode()


def check_password(password:str,password_hash:str):
    try:
        return bcrypt.checkpw(password.encode(),password_hash.encode())
    except ValueError:
        return False