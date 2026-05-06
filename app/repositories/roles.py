from sqlalchemy import select

from app.models.role import Role
from app.repositories.base import BaseRepository


class RolesRepository(BaseRepository):

    async def get_by_name(self, name: str) -> Role | None:
        query = select(Role).where(Role.name == name).limit(1)
        return await self.session.scalar(query)
