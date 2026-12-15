
from fastapi import APIRouter, Depends

from app.services.auth_dependency import get_current_user

router = APIRouter(
    prefix="/api/v1/users",
    tags=["Users"]
)


@router.get("/me")
async def get_my_profile(
    current_user: dict = Depends(get_current_user)
):
    return {
        "user_id": current_user["user_id"],
        "name": current_user["name"],
        "email": current_user["email"]
    }
