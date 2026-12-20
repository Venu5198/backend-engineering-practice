
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import (
    connect_to_database,
    close_database_connection
)

from app.routes.order_routes import router as order_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_to_database()
    yield
    await close_database_connection()


app = FastAPI(
    title="E-commerce Order Management API",
    description="Order creation, viewing and cancellation service",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(order_router)


@app.get("/")
async def root():
    return {
        "service": "Order Management Service",
        "status": "running"
    }


@app.get("/health")
async def health():
    return {
        "service": "order-service",
        "status": "healthy"
    }
