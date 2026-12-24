import os
from datetime import datetime, timezone
from pathlib import Path
from fastapi import FastAPI

app = FastAPI(title="Task 10 - Hardened FastAPI", version="1.0.0")
LOG_FILE = Path("/app/logs/requests.log")
TMP_FILE = Path("/tmp/status.txt")


@app.get("/")
def root():
    ts = datetime.now(timezone.utc).isoformat()
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(f"{ts} GET /\n")
    TMP_FILE.write_text(f"last_hit={ts}\n", encoding="utf-8")
    return {
        "message": "Hardened non-root read-only FastAPI",
        "uid": os.getuid(),
        "gid": os.getgid(),
        "log_file": str(LOG_FILE),
    }


@app.get("/health")
def health():
    return {"status": "healthy", "uid": os.getuid()}
