def test_create_task_success(client):
    response = client.post(
        "/tasks",
        headers={"X-User-Id": "10"},
        json={
            "title": "Подготовить тесты",
            "description": "Интеграционные тесты",
            "status": "todo",
            "priority": 4,
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["owner_id"] == 10


def test_create_task_title_too_short(client):
    response = client.post(
        "/tasks",
        headers={"X-User-Id": "10"},
        json={"title": "ab", "description": None, "status": "todo", "priority": 1},
    )
    assert response.status_code == 422


def test_missing_user_header_returns_401(client):
    response = client.get("/tasks")
    assert response.status_code == 401


def test_user_sees_only_own_tasks(client):
    client.post("/tasks", headers={"X-User-Id": "10"}, json={"title": "Aaa", "status": "todo", "priority": 1})
    client.post("/tasks", headers={"X-User-Id": "11"}, json={"title": "Bbb", "status": "todo", "priority": 2})

    response = client.get("/tasks", headers={"X-User-Id": "10"})
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["owner_id"] == 10


def test_task_filtering_by_status_and_min_priority(client):
    headers = {"X-User-Id": "10"}
    client.post("/tasks", headers=headers, json={"title": "One", "status": "todo", "priority": 1})
    client.post("/tasks", headers=headers, json={"title": "Two", "status": "done", "priority": 5})
    client.post("/tasks", headers=headers, json={"title": "Tre", "status": "done", "priority": 2})

    response = client.get("/tasks?status=done&min_priority=3", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Two"


def test_update_task_status_success(client):
    headers = {"X-User-Id": "10"}
    create = client.post("/tasks", headers=headers, json={"title": "Task", "status": "todo", "priority": 3})
    task_id = create.json()["id"]

    response = client.patch(f"/tasks/{task_id}/status", headers=headers, json={"status": "done"})
    assert response.status_code == 200
    assert response.json()["status"] == "done"


def test_get_foreign_or_missing_task_returns_404(client):
    create = client.post("/tasks", headers={"X-User-Id": "10"}, json={"title": "Task", "status": "todo", "priority": 3})
    task_id = create.json()["id"]

    foreign = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "11"})
    missing = client.get("/tasks/999", headers={"X-User-Id": "10"})

    assert foreign.status_code == 404
    assert missing.status_code == 404


def test_delete_task_success(client):
    headers = {"X-User-Id": "10"}
    create = client.post("/tasks", headers=headers, json={"title": "Task", "status": "todo", "priority": 3})
    task_id = create.json()["id"]

    delete_response = client.delete(f"/tasks/{task_id}", headers=headers)
    get_response = client.get(f"/tasks/{task_id}", headers=headers)

    assert delete_response.status_code == 204
    assert get_response.status_code == 404
