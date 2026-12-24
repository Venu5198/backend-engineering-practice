# syntax=docker/dockerfile:1
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# 1. Copy only dependency manifest so source edits keep the pip layer cached.
COPY requirements.txt .

# 2. BuildKit cache mount reuses downloaded wheels across rebuilds without bloating the image.
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r requirements.txt

# 3. Copy application code last (changes most frequently).
COPY main.py .

RUN addgroup --system app && adduser --system --ingroup app app
USER app

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
