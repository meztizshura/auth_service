from sqlalchemy import Column, ForeignKey

from app.db.session import Base

class UserRole(Base):
    __tablename__ = "user_role"

    user_id = Column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    role_id = Column(ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True)

class RolePermission(Base):
    __tablename__ = "role_permission"

    role_id = Column(ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True)
    permission_id = Column(ForeignKey("permissions.id", ondelete="CASCADE"), primary_key=True)
