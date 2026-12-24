import socket
from fastapi import FastAPI

app = FastAPI(title="Task 05 - Backend FastAPI", version="1.0.0")


@app.get("/health")
def health():
    return {"status": "healthy", "hostname": socket.gethostname()}


@app.get("/api/message")
def message():
    return {
        "service": "backend",
        "message": "Hello from FastAPI over user-defined Docker network!",
        "hostname": socket.gethostname(),
    }
