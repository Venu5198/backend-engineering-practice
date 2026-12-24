import os
from fastapi import FastAPI

app = FastAPI(title="Task 08 - Compose Watch FastAPI", version="1.0.0")


@app.get("/")
def root():
    return {
        "message": "Hello from Compose Watch dev workflow",
        "env": os.getenv("APP_ENV", "production"),
        "version": "1.0.0",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}
