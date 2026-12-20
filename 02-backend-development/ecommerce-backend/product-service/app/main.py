from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import (
    connect_to_database,
    close_database_connection
)

from app.routes.product_routes import router as product_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_to_database()

    yield

    await close_database_connection()


app = FastAPI(
    title="E-commerce Product Management API",
    description="Product CRUD and stock management service",
    version="1.0.0",
    lifespan=lifespan
)


app.include_router(product_router)


@app.get("/")
async def root():
    return {
        "service": "Product Management Service",
        "status": "running"
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "product-service"
    }