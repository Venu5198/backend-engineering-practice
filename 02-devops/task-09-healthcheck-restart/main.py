from pathlib import Path
from fastapi import FastAPI, HTTPException

app = FastAPI(title="Task 09 - Healthcheck FastAPI", version="1.0.0")
FLAG_FILE = Path("/tmp/dependency_down")


@app.get("/")
def root():
    return {"message": "Task 09 Healthcheck Demo", "dependency_up": not FLAG_FILE.exists()}


@app.get("/health")
def health():
    if FLAG_FILE.exists():
        raise HTTPException(status_code=503, detail="Simulated dependency failure")
    return {"status": "healthy"}


@app.post("/simulate/down")
def simulate_down():
    FLAG_FILE.write_text("down")
    return {"dependency": "down"}


@app.post("/simulate/up")
def simulate_up():
    FLAG_FILE.unlink(missing_ok=True)
    return {"dependency": "up"}
