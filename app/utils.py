import jwt
import bcrypt
from datetime import datetime,timedelta
from .config import Config

def hash_password(password:str) ->str:
    return bcrypt.hashpw(password.encode("utf-8"),bcrypt.gensalt()).decode('utf-8')

def verify_password(plain_password:str,hashed_password:str) ->bool:
    return bcrypt.checkpw(plain_password.encode('utf-8'),hashed_password.encode('utf-8'))

def create_jwt_token(user_id:int,email:str)->str:
    payload={
        "user_id":user_id,
        "email":email,
        "exp":datetime.utcnow()+timedelta(minutes=Config.ACCESS_TOKEN_EXPIRE_MINUTES)
    }
    return jwt.encode(payload,Config.SECRET_KEY,algorithm="HS256")

def decode_jwt_token(token:str):
    try:
        payload=jwt.decode(token,Config.SECRET_KEY,algorithms=["HS256"])
        return payload
    except:
        return None    