
from fastapi import APIRouter, Depends

from app.services.authorization import require_role

router = APIRouter(
    prefix="/api/v1/admin",
    tags=["Admin"]
)


@router.get("/dashboard")
async def admin_dashboard(
    admin: dict = Depends(require_role("admin"))
):
    return {
        "message": "Welcome to the admin dashboard",
        "admin_email": admin["email"]
    }
