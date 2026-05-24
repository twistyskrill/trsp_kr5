from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


class TaskCreate(BaseModel):
    title: str = Field(min_length=3, max_length=80)
    description: Optional[str] = None
    status: TaskStatus = TaskStatus.TODO
    priority: int = Field(ge=1, le=5)


class Task(TaskCreate):
    id: int
    owner_id: int


class TaskStatusUpdate(BaseModel):
    status: TaskStatus


class User(BaseModel):
    id: int
    role: str = "user"


class RoomUsersResponse(BaseModel):
    room_id: str
    users: list[str]


class HealthResponse(BaseModel):
    status: str
    env: str


class AdminStatsResponse(BaseModel):
    total_tasks: int
    by_status: dict[str, int]


class WsMessageIn(BaseModel):
    type: str
    text: str


class WsBroadcastMessage(BaseModel):
    type: str
    room_id: str
    username: str
    text: str


class WsErrorMessage(BaseModel):
    type: str = "error"
    detail: str


class WsUserEvent(BaseModel):
    type: str
    room_id: str
    username: str


class OpenApiTags(BaseModel):
    tags: list[dict[str, Any]]
