from fastapi import FastAPI

app = FastAPI(title="Task 03 - Optimized FastAPI", version="1.0.0")


@app.get("/")
def root():
    return {"message": "Optimized FastAPI image", "task": "03"}


@app.get("/health")
def health():
    return {"status": "healthy"}

