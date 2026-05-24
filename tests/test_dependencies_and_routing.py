def test_users_me_returns_current_user(client):
    response = client.get("/users/me", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert response.status_code == 200
    assert response.json() == {"id": 10, "role": "user"}


def test_missing_header_returns_401(client):
    response = client.get("/users/me")
    assert response.status_code == 401


def test_regular_user_gets_403_for_admin_stats(client):
    response = client.get("/admin/stats", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert response.status_code == 403


def test_admin_gets_stats_for_all_tasks(client):
    client.post("/tasks", headers={"X-User-Id": "10"}, json={"title": "T1a", "status": "todo", "priority": 1})
    client.post("/tasks", headers={"X-User-Id": "10"}, json={"title": "T2b", "status": "done", "priority": 2})
    client.post("/tasks", headers={"X-User-Id": "11"}, json={"title": "T3c", "status": "in_progress", "priority": 3})

    response = client.get("/admin/stats", headers={"X-User-Id": "1", "X-User-Role": "admin"})
    assert response.status_code == 200
    assert response.json() == {
        "total_tasks": 3,
        "by_status": {"todo": 1, "in_progress": 1, "done": 1},
    }


def test_user_cannot_delete_foreign_task_via_tasks_route(client):
    create = client.post("/tasks", headers={"X-User-Id": "10"}, json={"title": "Task", "status": "todo", "priority": 2})
    task_id = create.json()["id"]

    response = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "11"})
    assert response.status_code == 404


def test_admin_can_delete_foreign_task_via_admin_route(client):
    create = client.post("/tasks", headers={"X-User-Id": "10"}, json={"title": "Task", "status": "todo", "priority": 2})
    task_id = create.json()["id"]

    response = client.delete(f"/admin/tasks/{task_id}", headers={"X-User-Id": "1", "X-User-Role": "admin"})
    assert response.status_code == 204


def test_openapi_has_required_tags(client):
    response = client.get("/openapi.json")
    assert response.status_code == 200
    tags = {item["name"] for item in response.json().get("tags", [])}
    assert {"tasks", "users", "admin"}.issubset(tags)


def test_health_route(client):
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert "env" in body
