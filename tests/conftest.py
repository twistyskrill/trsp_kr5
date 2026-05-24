import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import ROOM_MANAGER, TASK_STORAGE


@pytest.fixture()
def client() -> TestClient:
    TASK_STORAGE.clear()
    ROOM_MANAGER.clear()
    with TestClient(app) as test_client:
        yield test_client
