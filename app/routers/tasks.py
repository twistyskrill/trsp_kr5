from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app.dependencies import get_current_user, get_storage
from app.schemas import Task, TaskCreate, TaskStatus, TaskStatusUpdate, User
from app.storage import TaskStorage

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    current_user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
) -> Task:
    return storage.create_task(owner_id=current_user.id, payload=payload)


@router.get("", response_model=list[Task])
def list_tasks(
    status_filter: Optional[TaskStatus] = Query(default=None, alias="status"),
    min_priority: Optional[int] = Query(default=None, ge=1, le=5),
    current_user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
) -> list[Task]:
    return storage.list_tasks(owner_id=current_user.id, status=status_filter, min_priority=min_priority)


@router.get("/{task_id}", response_model=Task)
def get_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
) -> Task:
    task = storage.get_task_for_owner(task_id=task_id, owner_id=current_user.id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@router.patch("/{task_id}/status", response_model=Task)
def update_task_status(
    task_id: int,
    payload: TaskStatusUpdate,
    current_user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
) -> Task:
    updated = storage.update_task_status_for_owner(task_id=task_id, owner_id=current_user.id, payload=payload)
    if updated is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return updated


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
) -> Response:
    deleted = storage.delete_task_for_owner(task_id=task_id, owner_id=current_user.id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
