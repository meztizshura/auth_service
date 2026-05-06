from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from starlette import status

from app.models.user import User
from app.schemas.token import Token
from app.schemas.user import UserCreate, UserOut, UserLogin, UserUpdate
from app.services.auth import AuthService, get_current_user
from app.core.security import create_access_token
from app.decorators import check_permission

router = APIRouter()


@router.get("/me", response_model=UserOut)
@check_permission("view")
async def get_me(current_user: Annotated[User, Depends(get_current_user)]):
    return current_user

@router.post("/register", response_model=UserOut)
async def register(
    user_data: UserCreate,
    auth_service: Annotated[AuthService, Depends()]
    # ToDo Добавить проверку повторного ввода пароля
):
    return await auth_service.register_new_user(user_data)


@router.post("/login", response_model=Token)
async def login(
    user_data: UserLogin,
    auth_service: Annotated[AuthService, Depends()],
):
    user = await auth_service.authenticate_user(user_data.email, user_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный email или пароль",
        )

    access_token = create_access_token(user)

    return {"access_token": access_token, "token_type": "bearer"}

@router.patch("/me", response_model=UserOut)
@check_permission("edit")
async def update_profile(
    user_data: UserUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    auth_service: Annotated[AuthService, Depends()],
):
    return await auth_service.update_user(current_user, user_data)

@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
@check_permission("delete")
async def delete_account(
    request: Request,
    current_user: Annotated[User, Depends(get_current_user)],
    auth_service: Annotated[AuthService, Depends()],
):
    await auth_service.soft_delete_user(current_user)
    await auth_service.logout_user(request.headers.get("Authorization").replace("Bearer ", ""))
    return None

@router.post("/logout")
async def logout(
    request: Request,
    auth_service: Annotated[AuthService, Depends()],
):
    await auth_service.logout_user(request.headers.get("Authorization").replace("Bearer ", ""))
    return {"message": "Вы успешно вышли из системы"}
