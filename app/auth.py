from .database import get_db_connection
from .utils import hash_password, verify_password, create_jwt_token

def register_user(email:str,password:str,full_name:str=None):
    conn=get_db_connection()
    cur=conn.cursor()
    try:
        hashed=hash_password(password)
        cur.execute(
            "INSERT INTO users (email, hashed_password, full_name) VALUES (%s, %s, %s) RETURNING id",
            (email, hashed, full_name)
        )
        user_id=cur.fetchone()['id']
        conn.commit()
        return {"id":user_id,"email":email}
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cur.close()
        conn.close()
       
def login_user(email:str,password:str):
    conn=get_db_connection()
    cur=conn.cursor()
    try:
        cur.execute("SELECT * FROM users WHERE email=%s",(email,))
        user=cur.fetchone()
        if user and verify_password(password,user['hashed_password']):
            token=create_jwt_token(user['id'],user['email'])
            return {"access_token":token,"token_type":"bearer","user":dict(user)}
        return None
    finally:
        cur.close()
        conn.close()

