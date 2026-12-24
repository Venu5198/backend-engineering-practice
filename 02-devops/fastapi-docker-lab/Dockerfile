# syntax=docker/dockerfile:1
# Unified multi-target Dockerfile for the FastAPI Docker Lab (Tasks 4, 7, 8, 9, 10).
#   - target: dev   -> includes pytest, httpx, tests/, --reload (Task 8)
#   - target: prod  -> compiled Cython .so, no compilers/tests/dev tools, non-root, HEALTHCHECK

FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    WORK_DIR="/tmp/app-work"

WORKDIR /app


# ---- Development target (Task 8: Compose Watch + tests) ----
FROM base AS dev

ENV APP_ENV=development

COPY requirements.txt requirements-dev.txt ./
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r requirements.txt -r requirements-dev.txt

COPY app/ ./app/
COPY tests/ ./tests/

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]


# ---- Builder stage for production (Task 4: compile native C extension) ----
FROM base AS builder

RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc libc6-dev \
    && rm -rf /var/lib/apt/lists/*

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt ./requirements.txt
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --upgrade pip \
    && pip install -r requirements.txt \
    && pip install Cython setuptools wheel

COPY setup.py ./setup.py
COPY app/ ./app/

RUN python setup.py build_ext --inplace \
    && rm -f app/scoring.py app/scoring.c \
    && rm -rf build *.egg-info \
    && pip uninstall -y Cython setuptools wheel


# ---- Production target (Tasks 4, 7, 8, 9, 10) ----
FROM base AS prod

ENV APP_ENV=production \
    PATH="/opt/venv/bin:$PATH"

COPY --from=builder /opt/venv /opt/venv
COPY --from=builder /app/app ./app

RUN groupadd --gid 10001 appgroup \
    && useradd --uid 10001 --gid appgroup --no-create-home --shell /usr/sbin/nologin appuser \
    && mkdir -p /tmp/app-work \
    && chown -R appuser:appgroup /tmp/app-work

USER 10001:10001

EXPOSE 8000

# Task 9: HEALTHCHECK marks container unhealthy on failure (does NOT auto-restart it).
HEALTHCHECK --interval=5s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request, sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/health/ready', timeout=2).status == 200 else 1)"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
