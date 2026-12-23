# Single-stage Dockerfile for payment-api (deliberately uses full python:3.14 image
# to compare size and layers against the multi-stage build).

FROM python:3.14

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY 02-devops/docker-single-stage/payment-api/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY 02-backend-development/payment-api/main.py ./main.py

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
