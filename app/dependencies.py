from typing import Optional

from fastapi import Depends, Header, HTTPException, status

from app.schemas import User
from app.storage import TASK_STORAGE, TaskStorage


def get_current_user(x_user_id: Optional[str] = Header(default=None), x_user_role: str = Header(default="user")) -> User:
    if x_user_id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="X-User-Id header is required")

    try:
        user_id = int(x_user_id)
    except (TypeError, ValueError) as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid X-User-Id header") from exc

    return User(id=user_id, role=x_user_role)


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin role required")
    return user


def get_storage() -> TaskStorage:
    return TASK_STORAGE
