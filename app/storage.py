from __future__ import annotations

from collections import defaultdict
from typing import Optional

from fastapi import WebSocket

from app.schemas import Task, TaskCreate, TaskStatus, TaskStatusUpdate


class TaskStorage:
    def __init__(self) -> None:
        self.tasks: dict[int, Task] = {}
        self.next_id: int = 1

    def clear(self) -> None:
        self.tasks.clear()
        self.next_id = 1

    def create_task(self, owner_id: int, payload: TaskCreate) -> Task:
        task = Task(id=self.next_id, owner_id=owner_id, **payload.model_dump())
        self.tasks[self.next_id] = task
        self.next_id += 1
        return task

    def list_tasks(self, owner_id: int, status: Optional[TaskStatus], min_priority: Optional[int]) -> list[Task]:
        result = [task for task in self.tasks.values() if task.owner_id == owner_id]
        if status is not None:
            result = [task for task in result if task.status == status]
        if min_priority is not None:
            result = [task for task in result if task.priority >= min_priority]
        return result

    def get_task_for_owner(self, task_id: int, owner_id: int) -> Optional[Task]:
        task = self.tasks.get(task_id)
        if not task or task.owner_id != owner_id:
            return None
        return task

    def update_task_status_for_owner(self, task_id: int, owner_id: int, payload: TaskStatusUpdate) -> Optional[Task]:
        task = self.get_task_for_owner(task_id, owner_id)
        if task is None:
            return None
        task.status = payload.status
        self.tasks[task_id] = task
        return task

    def delete_task_for_owner(self, task_id: int, owner_id: int) -> bool:
        task = self.get_task_for_owner(task_id, owner_id)
        if task is None:
            return False
        del self.tasks[task_id]
        return True

    def admin_delete_task(self, task_id: int) -> bool:
        if task_id not in self.tasks:
            return False
        del self.tasks[task_id]
        return True

    def stats(self) -> dict[str, object]:
        by_status: dict[str, int] = {"todo": 0, "in_progress": 0, "done": 0}
        for task in self.tasks.values():
            by_status[task.status.value] += 1
        return {
            "total_tasks": len(self.tasks),
            "by_status": by_status,
        }


class RoomManager:
    def __init__(self) -> None:
        self._rooms: dict[str, list[tuple[str, WebSocket]]] = defaultdict(list)

    def clear(self) -> None:
        self._rooms.clear()

    async def connect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self._rooms[room_id].append((username, websocket))

    def disconnect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        if room_id not in self._rooms:
            return
        self._rooms[room_id] = [
            (name, ws) for name, ws in self._rooms[room_id] if not (name == username and ws is websocket)
        ]
        if not self._rooms[room_id]:
            del self._rooms[room_id]

    async def broadcast(self, room_id: str, payload: dict) -> None:
        for _, ws in list(self._rooms.get(room_id, [])):
            await ws.send_json(payload)

    def get_users(self, room_id: str) -> list[str]:
        return [username for username, _ in self._rooms.get(room_id, [])]


TASK_STORAGE = TaskStorage()
ROOM_MANAGER = RoomManager()
