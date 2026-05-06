from sqlalchemy import select

from app.models.token import ExpiredToken
from app.repositories.base import BaseRepository


class TokenRepository(BaseRepository):
    async def expire(self, token: str):
        expired_token = ExpiredToken(token=token)
        self.session.add(expired_token)
        await self.session.commit()

    async def get(self, token: str) -> ExpiredToken | None:
        query = select(ExpiredToken).where(ExpiredToken.token == token).limit(1)
        return await self.session.scalar(query)
