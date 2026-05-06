from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime

from app.db.session import Base


class ExpiredToken(Base):
    __tablename__ = "expired_tokens"
    id = Column(Integer, primary_key=True, index=True)
    token = Column(String, unique=True, index=True)
    created_at = Column(DateTime(timezone=True), default=datetime.now(tz=timezone.utc))
