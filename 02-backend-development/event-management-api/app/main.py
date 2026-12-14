
from fastapi import FastAPI

from app.routes.event_routes import router as event_router


app = FastAPI(
    title="Event Management API",
    description="Backend API for managing events",
    version="1.0.0",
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
