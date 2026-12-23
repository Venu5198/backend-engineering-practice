# Stage 1: Builder — installs dependencies into a dedicated virtual environment.
# Compilers and pip caches stay inside this stage and are NOT copied to runtime.
FROM python:3.14 AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /build

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY 02-devops/docker-multi-stage/payment-api/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt


# Stage 2: Runtime — minimal slim image running as a non-root user.
FROM python:3.14-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH"

WORKDIR /app

COPY --from=builder /opt/venv /opt/venv
COPY 02-backend-development/payment-api/main.py ./main.py

# payment-api creates and writes to ./logs, so create and grant ownership to appuser.
RUN useradd --create-home --shell /bin/sh appuser \
    && mkdir -p /app/logs \
    && chown -R appuser:appuser /app

USER appuser

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
