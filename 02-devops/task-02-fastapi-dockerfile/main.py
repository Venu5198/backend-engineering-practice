from fastapi import FastAPI

app = FastAPI(title="Task 02 FastAPI Service", version="1.0.0")


@app.get("/")
def root():
    return {"message": "Hello from FastAPI in Docker", "task": "02"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/items/{item_id}")
def get_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "query": q}
