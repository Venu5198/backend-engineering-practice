
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.routes.event_routes import router as event_router
from app.database.mongodb import (
    connect_to_mongodb,
    close_mongodb_connection,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_to_mongodb()

    yield

    await close_mongodb_connection()


app = FastAPI(
    title="Event Management API",
    description="Backend API for managing events",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(event_router)


@app.get("/")
def root():
    return {
        "message": "Event Management API is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "Event Management API",
    }
