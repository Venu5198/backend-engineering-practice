"""Single FastAPI backend application shared across all 10 Docker lab tasks."""

from __future__ import annotations

import getpass
import os
import platform
import socket
import tempfile
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query, Response, status
from pydantic import BaseModel, Field

from app import scoring

APP_VERSION = "1.0.0"
APP_ENV = os.getenv("APP_ENV", "production")
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
WORK_DIR = Path(os.getenv("WORK_DIR", os.path.join(tempfile.gettempdir(), "app-work")))
DEP_FLAG_FILE = WORK_DIR / "dep_broken"

# In-memory fallback used when DATABASE_URL is not configured (Tasks 2-5, 8-10).
_MEMORY_ITEMS: list[dict[str, Any]] = [
    {"id": 1, "title": "Build NGINX server (Task 1)"},
    {"id": 2, "title": "Containerize FastAPI service (Task 2)"},
]
_NEXT_ID = 3
_MEMORY_DEP_BROKEN = False

app = FastAPI(title="FastAPI Docker Lab", version=APP_VERSION)


class ItemCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)


def _storage_mode() -> str:
    return "postgres" if DATABASE_URL else "memory"


def _ensure_work_dir() -> bool:
    try:
        WORK_DIR.mkdir(parents=True, exist_ok=True)
        return True
    except OSError:
        return False


def _is_dep_broken() -> bool:
    if os.getenv("SIMULATE_BROKEN_DEP", "false").lower() in ("1", "true", "yes"):
        return True
    if _MEMORY_DEP_BROKEN:
        return True
    return DEP_FLAG_FILE.exists()


def _check_postgres() -> tuple[bool, str]:
    if not DATABASE_URL:
        return True, "not_configured"
    try:
        import psycopg

        with psycopg.connect(DATABASE_URL, connect_timeout=2) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
        return True, "connected"
    except Exception as exc:
        return False, str(exc)


def _ensure_postgres_table(conn: Any) -> None:
    with conn.cursor() as cur:
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS items (
                id SERIAL PRIMARY KEY,
                title TEXT NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
            """
        )
    conn.commit()


def _read_effective_caps() -> str | None:
    status_file = Path("/proc/self/status")
    if not status_file.exists():
        return None
    for line in status_file.read_text(encoding="utf-8", errors="ignore").splitlines():
        if line.startswith("CapEff:"):
            return line.split(":", 1)[1].strip()
    return None


def _current_user() -> str:
    try:
        return getpass.getuser()
    except Exception:
        return str(os.getuid()) if hasattr(os, "getuid") else "unknown"


@app.get("/")
def root() -> dict[str, Any]:
    return {
        "service": "fastapi-docker-lab",
        "version": APP_VERSION,
        "env": APP_ENV,
        "hostname": socket.gethostname(),
        "storage_mode": _storage_mode(),
        "compiled_module": scoring.is_compiled(),
    }


@app.get("/health")
def health() -> dict[str, str]:
    """Lightweight liveness check."""
    return {"status": "ok"}


@app.get("/health/ready")
def health_ready(response: Response) -> dict[str, Any]:
    """Readiness check verifying simulated dependency state and PostgreSQL (if enabled)."""
    if _is_dep_broken():
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {
            "status": "unhealthy",
            "reason": "simulated_dependency_failure",
            "storage_mode": _storage_mode(),
        }

    db_ok, db_detail = _check_postgres()
    if not db_ok:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {
            "status": "unhealthy",
            "reason": "database_unreachable",
            "detail": db_detail,
            "storage_mode": _storage_mode(),
        }

    return {
        "status": "ready",
        "database": db_detail,
        "storage_mode": _storage_mode(),
    }


@app.post("/simulate/dependency")
def simulate_dependency(healthy: bool = Query(..., description="Set false to simulate dependency outage")) -> dict[str, Any]:
    """Toggle simulated dependency failure for Task 9 HEALTHCHECK testing."""
    global _MEMORY_DEP_BROKEN
    _MEMORY_DEP_BROKEN = not healthy
    persisted = False
    if _ensure_work_dir():
        try:
            if healthy:
                DEP_FLAG_FILE.unlink(missing_ok=True)
            else:
                DEP_FLAG_FILE.write_text("broken\n", encoding="utf-8")
            persisted = True
        except OSError:
            persisted = False

    return {
        "healthy": healthy,
        "flag_persisted": persisted,
        "flag_path": str(DEP_FLAG_FILE),
    }


@app.get("/items")
def list_items() -> dict[str, Any]:
    if DATABASE_URL:
        try:
            import psycopg

            with psycopg.connect(DATABASE_URL, connect_timeout=3) as conn:
                _ensure_postgres_table(conn)
                with conn.cursor() as cur:
                    cur.execute("SELECT id, title FROM items ORDER BY id ASC")
                    rows = [{"id": r[0], "title": r[1]} for r in cur.fetchall()]
            return {"storage_mode": "postgres", "count": len(rows), "items": rows}
        except Exception as exc:
            raise HTTPException(status_code=503, detail=f"Database error: {exc}") from exc

    return {"storage_mode": "memory", "count": len(_MEMORY_ITEMS), "items": _MEMORY_ITEMS}


@app.post("/items", status_code=status.HTTP_201_CREATED)
def create_item(payload: ItemCreate) -> dict[str, Any]:
    global _NEXT_ID
    title = payload.title.strip()
    if not title:
        raise HTTPException(status_code=422, detail="title must not be blank")

    if DATABASE_URL:
        try:
            import psycopg

            with psycopg.connect(DATABASE_URL, connect_timeout=3) as conn:
                _ensure_postgres_table(conn)
                with conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO items (title) VALUES (%s) RETURNING id, title",
                        (title,),
                    )
                    row = cur.fetchone()
                conn.commit()
            return {"storage_mode": "postgres", "item": {"id": row[0], "title": row[1]}}
        except Exception as exc:
            raise HTTPException(status_code=503, detail=f"Database error: {exc}") from exc

    item = {"id": _NEXT_ID, "title": title}
    _NEXT_ID += 1
    _MEMORY_ITEMS.append(item)
    return {"storage_mode": "memory", "item": item}


@app.delete("/items/{item_id}")
def delete_item(item_id: int) -> dict[str, Any]:
    if DATABASE_URL:
        try:
            import psycopg

            with psycopg.connect(DATABASE_URL, connect_timeout=3) as conn:
                _ensure_postgres_table(conn)
                with conn.cursor() as cur:
                    cur.execute("DELETE FROM items WHERE id = %s RETURNING id", (item_id,))
                    deleted = cur.fetchone()
                conn.commit()
            if not deleted:
                raise HTTPException(status_code=404, detail="Item not found")
            return {"storage_mode": "postgres", "deleted_id": item_id}
        except HTTPException:
            raise
        except Exception as exc:
            raise HTTPException(status_code=503, detail=f"Database error: {exc}") from exc

    for idx, item in enumerate(_MEMORY_ITEMS):
        if item["id"] == item_id:
            _MEMORY_ITEMS.pop(idx)
            return {"storage_mode": "memory", "deleted_id": item_id}
    raise HTTPException(status_code=404, detail="Item not found")


@app.get("/compute")
def compute(n: int = Query(100_000, ge=1, le=5_000_000)) -> dict[str, Any]:
    return scoring.compute_checksum(n)


@app.get("/status/runtime")
def runtime_status() -> dict[str, Any]:
    uid = os.getuid() if hasattr(os, "getuid") else None
    gid = os.getgid() if hasattr(os, "getgid") else None
    ro_probe = Path("/app/.ro_probe")
    try:
        ro_probe.write_text("probe", encoding="utf-8")
        ro_probe.unlink(missing_ok=True)
        readonly_root = False
    except OSError:
        readonly_root = True

    writable_tmp = False
    if _ensure_work_dir():
        try:
            rw_probe = WORK_DIR / ".rw_probe"
            rw_probe.write_text("ok", encoding="utf-8")
            rw_probe.unlink(missing_ok=True)
            writable_tmp = True
        except OSError:
            writable_tmp = False

    return {
        "uid": uid,
        "gid": gid,
        "user": _current_user(),
        "is_non_root": uid not in (None, 0),
        "hostname": socket.gethostname(),
        "python_version": platform.python_version(),
        "compiled_module": scoring.is_compiled(),
        "effective_caps": _read_effective_caps(),
        "readonly_root": readonly_root,
        "writable_tmp": writable_tmp,
        "work_dir": str(WORK_DIR),
        "storage_mode": _storage_mode(),
    }


@app.post("/write-test")
def write_test() -> dict[str, Any]:
    """Compare writing to rootfs (/app) vs scoped writable tmpfs (WORK_DIR)."""
    root_result: str
    try:
        p = Path("/app/forbidden.txt")
        p.write_text("should fail on hardened container", encoding="utf-8")
        p.unlink(missing_ok=True)
        root_result = "writable"
    except OSError as exc:
        root_result = f"blocked ({type(exc).__name__}: {exc.strerror})"

    tmp_result: str
    if _ensure_work_dir():
        try:
            p = WORK_DIR / "probe.txt"
            p.write_text("ok", encoding="utf-8")
            p.unlink(missing_ok=True)
            tmp_result = "writable"
        except OSError as exc:
            tmp_result = f"blocked ({type(exc).__name__}: {exc.strerror})"
    else:
        tmp_result = "blocked (could not create work_dir)"

    return {
        "root_fs_write": root_result,
        "work_dir_write": tmp_result,
        "work_dir": str(WORK_DIR),
    }
