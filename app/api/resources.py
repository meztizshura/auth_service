from typing import Annotated

from fastapi import APIRouter, Depends

from app.models.user import User
from app.decorators import check_permission
from app.services.auth import get_current_user

router = APIRouter()

@router.get("/admin-panel")
@check_permission("admin_panel")
async def get_admin_data(current_user: Annotated[User, Depends(get_current_user)]):
    return {
        "message": "Добро пожаловать в админку!",
        "user": current_user.email
    }
