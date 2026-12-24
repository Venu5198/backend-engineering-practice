# FROM: sets the base image (slim = smaller Debian + Python runtime)
FROM python:3.12-slim

# ENV: configure Python runtime behavior inside the container
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# WORKDIR: sets working directory for all subsequent instructions (auto-created)
WORKDIR /app

# COPY dependencies first to leverage Docker layer caching
COPY requirements.txt .

# RUN: executes a command during image build, creating a new layer
RUN pip install --no-cache-dir -r requirements.txt

# COPY application source code
COPY main.py .

# EXPOSE: documents the port the container listens on (does NOT publish to host)
EXPOSE 8000

# CMD (exec form): PID 1 receives SIGTERM directly for graceful shutdown
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
