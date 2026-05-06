from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.role import Role
from app.models.permission import Permission
from app.core.security import get_password_hash
from app.models.user import User


async def init_db(session: AsyncSession):
    permissions_data = [
        {"code": "view", "description": "Просмотр профиля"},
        {"code": "edit", "description": "Редактирование своего профиля"},
        {"code": "delete", "description": "Мягкое удаление аккаунта"},
        {"code": "admin_panel", "description": "Доступ к админ панели"}
    ]

    async with session.begin():
        for p in permissions_data:
            query = select(Permission).where(Permission.code == p["code"])
            perm = await session.scalar(query)
            if not perm:
                session.add(Permission(**p))

        await session.flush()

        all_perms_res = await session.scalars(select(Permission))
        all_perms = all_perms_res.all()

        query_admin = select(Role).where(Role.name == "admin")
        admin_role = await session.scalar(query_admin)
        if not admin_role:
            admin_role = Role(name="admin", permissions=all_perms)
            session.add(admin_role)

        query_user = select(Role).where(Role.name == "user")
        user_role = await session.scalar(query_user)
        if not user_role:
            user_role = Role(
                name="user",
                permissions=[perm for perm in all_perms if perm.code in ("view", "edit", "delete")],
            )
            session.add(user_role)

        await session.flush()

        query_admin_u = select(User).where(User.email == "admin@example.com")
        admin_user = await session.scalar(query_admin_u)
        if not admin_user:
            admin_user = User(
                email="admin@example.com",
                hashed_password=get_password_hash("admin123"),
                first_name="Админ",
                last_name="Админов",
                is_active=True,
                roles=[admin_role],
            )
            session.add(admin_user)

        query_default_u = select(User).where(User.email == "user@example.com")
        default_user = await session.scalar(query_default_u)
        if not default_user:
            default_user = User(
                email="user@example.com",
                hashed_password=get_password_hash("user123"),
                first_name="Юзер",
                last_name="Юзеров",
                is_active=True,
                roles=[user_role],
            )
            session.add(default_user)
