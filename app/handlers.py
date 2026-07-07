import json
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs,urlparse
from .auth import register_user,login_user
from .utils import decode_jwt_token
from .database import get_db_connection

class APIHandler(BaseHTTPRequestHandler):
    def _set_headers(self,status=200):
        self.send_response(status)
        self.send_header('Content-type','application/json')
        self.send_header('Access-Control-Allow-Origin','*')
        self.send_header('Access-Control-Allow-Methods','GET,POST,PUT,DELETE,OPTIONS')
        self.send_header('Access-Control-Allow-Headers','Content-Type,Authorization')
        self.end_headers

    def do_OPTIONS(self):
        self._set_headers(200)

    def do_POST(self):
        if self.path=="/register":
            self.register()
        elif self.path=="/login":
            self.login()
        elif self.path=="/tasks":
            self.create_task()
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({"error":"Not Found"}).encode())

    def do_GET(self):
        if self.path.startswith("/tasks"):
            self.get_tasks()
        else:
            self.set_headers(404)
            self.wfile.write(json.dumps({"message":"Welcome to TaskFlow API"}).encode())
    def do_PUT(self):
        if self.path.startswith("/tasks/"):
            self.update_task()
        else:
            self._set_headers(404)
    def do_DELETE(self):
        if self.path.startswith("/tasks/"):
            self.delete_task()
        else:
            self._set_headers(404)

    def register(self):
        try:
            length = int(self.headers.get('Content-Length', 0))
            if length == 0:
                raise ValueError("No data received")
            
            data = json.loads(self.rfile.read(length).decode('utf-8'))
            
            email = data.get('email')
            password = data.get('password')
            full_name = data.get('full_name')
            
            if not email or not password:
                self._set_headers(400)
                self.wfile.write(json.dumps({"error": "Email and password are required"}).encode())
                return
            
            user = register_user(email, password, full_name)
            
            self._set_headers(201)
            self.wfile.write(json.dumps({
                "message": "User created successfully",
                "user": user
            }).encode())
            
        except json.JSONDecodeError:
            self._set_headers(400)
            self.wfile.write(json.dumps({"error": "Invalid JSON format"}).encode())
        except Exception as e:
            print("Register Error:", str(e))   
            self._set_headers(500)
            self.wfile.write(json.dumps({"error": str(e)}).encode())

    def login(self):
        length=int(self.headers.get('Content-Length'))
        data=json.loads(self.rfile.read(length).decode())

        result=login_user(data['email'],data['password'])
        if result:
            self._set_headers(200)
            self.wfile.write(json.dumps(result).encode())
        else:
            self._set_headers(401)
            self.wfile.write(json.dumps({"error":"Invalid credentials"}).encode())
    
    def get_current_user(self):
        auth=self.headers.get('Authorization')
        if not auth or not auth.startswith("Bearer "):
            return None
        token=auth.split(" ")[1]
        return decode_jwt_token(token)
    
    def create_task(self):
        user=self.get_current_user()
        if not user:
            self._set_headers(401)
            self.wfile.write(json.dumps({"error":"Unauthorized"}).encode())
            return 
        length=int(self.headers.get('Content-Length'))
        data=json.loads(self.rfile.read(length).decode())

        conn=get_db_connection()
        cur=conn.cursor()
        cur.execute(
            "INSERT INTO tasks (title, description, status, owner_id) VALUES (%s, %s, %s, %s) RETURNING *",
            (data['title'], data.get('description'), data.get('status', 'todo'), user['user_id'])
        )
        task=cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()

        self._set_headers(201)
        self.wfile.write(json.dumps(dict(task)).encode())

    def get_tasks(self):
        user=self.get_current_user()
        if not user:
            self._set_headers(401)
            self.wfile.write(json.dumps({"error":"Unauthorized"}).encode())
            return
        conn=get_db_connection()
        cur=conn.cursor()
        cur.execute("SELECT * FROM tasks WHERE owner_id = %s ORDER BY created_at DESC", (user['user_id'],))
        tasks=cur.fetchall()
        cur.close()
        conn.close()
        self._set_headers(200)
        self.wfile.write(json.dumps([dict(t) for t in tasks]).encode())