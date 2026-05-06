import functools

from fastapi import HTTPException, status

from app.models.user import User


def check_permission(permission: str):
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(current_user: User, *args, **kwargs):
            user_perms = (perm.code for role in current_user.roles for perm in role.permissions)
            if permission not in user_perms:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Недостаточно прав. Требуется: {permission}"
                )
            return await func(current_user=current_user, *args, **kwargs)
        return wrapper

    return decorator
