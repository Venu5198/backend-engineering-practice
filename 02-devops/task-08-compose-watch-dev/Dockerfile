# syntax=docker/dockerfile:1
FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY requirements.txt .

# --- Dev stage: includes pytest, httpx, tests/, and hot reload ---
FROM base AS dev
COPY requirements-dev.txt .
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r requirements-dev.txt
COPY app ./app
COPY tests ./tests
ENV APP_ENV=development
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

# --- Prod stage: runtime deps + app code only, non-root user ---
FROM base AS prod
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r requirements.txt
COPY app ./app
RUN addgroup --system app && adduser --system --ingroup app app
USER app
ENV APP_ENV=production
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
