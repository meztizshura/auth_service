from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated
from fastapi import Depends

from app.db.session import get_db

class BaseRepository:
    def __init__(self, session: Annotated[AsyncSession, Depends(get_db)]):
        self.session = session
