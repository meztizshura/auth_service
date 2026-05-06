from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload

from app.models.user import User
from app.models.role import Role
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository):

    async def get_by_email(self, email: str) -> User | None:
        query = (
            select(User)
            .options(
                selectinload(User.roles).selectinload(Role.permissions)
            )
            .where(
                and_(
                    User.email == email,
                    User.is_active == True,
                )
            )
            .limit(1)
        )
        return await self.session.scalar(query)

    async def create(self, data: dict, hashed_password: str, roles: list[Role]) -> User:
        db_user = User(
            **data,
            hashed_password=hashed_password,
            roles=roles,
        )
        self.session.add(db_user)
        await self.session.commit()
        await self.session.refresh(db_user)
        return db_user

    async def update(self, user: User, data: dict) -> User:
        for key, value in data.items():
            setattr(user, key, value)

        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user
