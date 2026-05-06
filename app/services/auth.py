from typing import Annotated

from fastapi import HTTPException, status, Depends, Request
from jose import jwt, JWTError

from app.core.config import settings
from app.repositories.roles import RolesRepository
from app.repositories.token import TokenRepository
from app.repositories.user import UserRepository
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import get_password_hash, verify_password


async def get_current_user(
    request: Request,
    token_repository: Annotated[TokenRepository, Depends()],
    user_repository: Annotated[UserRepository, Depends()],
) -> User:
    token = request.headers.get("Authorization").replace("Bearer ", "")
    expired = await token_repository.get(token=token)
    if expired:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Токен недействителен (выполнен выход)"
        )
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Не удалось подтвердить личность",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = await user_repository.get_by_email(email=email)
    if user is None or not user.is_active:
        raise credentials_exception

    return user


class AuthService:
    def __init__(
        self,
        user_repository: Annotated[UserRepository, Depends(UserRepository)],
        roles_repository: Annotated[RolesRepository, Depends(RolesRepository)],
        token_repository: Annotated[TokenRepository, Depends(TokenRepository)],
    ):
        self.user_repository = user_repository
        self.roles_repository = roles_repository
        self.token_repository = token_repository

    async def register_new_user(self, user_data: UserCreate) -> User:
        existing_user = await self.user_repository.get_by_email(email=str(user_data.email))
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User with this email already exists"
            )

        hashed_pwd = get_password_hash(user_data.password)

        user_role = await self.roles_repository.get_by_name(name="user")
        if not user_role:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Default role 'user' not found in database"
            )

        data_for_creation = user_data.model_dump(exclude={"password", "password_repeat"})

        return await self.user_repository.create(data=data_for_creation, hashed_password=hashed_pwd, roles=[user_role])

    async def authenticate_user(self, email: str, password: str) -> User | None:
        user = await self.user_repository.get_by_email(email=email)
        if not user:
            return None

        if not verify_password(password, user.hashed_password):
            return None

        return user

    async def update_user(self, current_user: User, user_data: UserUpdate) -> User:
        user_data = user_data.model_dump(exclude_unset=True)
        return await self.user_repository.update(current_user, user_data)

    async def soft_delete_user(self, current_user: User) -> None:
        await self.user_repository.update(current_user, {"is_active": False})

    async def logout_user(self, token: str):
        await self.token_repository.expire(token)
