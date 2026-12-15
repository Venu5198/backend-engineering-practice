
from contextlib import asynccontextmanager

from fastapi import FastAPI
from app.routes.auth_routes import router as auth_router
from app.routes.admin_routes import router as admin_router
from app.routes.user_routes import router as user_router


from app.routes.event_routes import router as event_router
from app.database.mongodb import (
    connect_to_mongodb,
    close_mongodb_connection,
)
from app.routes.registration_routes import router as registration_router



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
app.include_router(auth_router)
app.include_router(user_router)
app.include_router(admin_router)
app.include_router(registration_router)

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
