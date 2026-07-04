from http.server import HTTPServer
from .handlers import APIHandler
from .database import init_db
from .config import Config

def run_server(port=8000):
    init_db()
    server=HTTPServer(('localhost',port),APIHandler)
    print(f"Server running on http://localhost:{port}")
    print("Available endpoints: /register,/login,/tasks")
    server.serve_forever()

if __name__=="__main__":
    run_server()
    