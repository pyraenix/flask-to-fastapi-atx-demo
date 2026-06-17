"""Todo API tests."""

import pytest
from fastapi.testclient import TestClient
from src.app import app, todos


@pytest.fixture(autouse=True)
def reset_store():
    """Reset in-memory store between tests."""
    import src.app
    src.app.todos.clear()
    src.app.next_id = 1


@pytest.fixture
def client():
    return TestClient(app)


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_create_todo(client):
    r = client.post("/api/todos", json={"title": "Buy milk", "priority": "low"})
    assert r.status_code == 201
    data = r.json()
    assert data["title"] == "Buy milk"
    assert data["status"] == "pending"
    assert data["priority"] == "low"


def test_create_todo_missing_title(client):
    r = client.post("/api/todos", json={"description": "no title"})
    assert r.status_code == 422


def test_list_todos(client):
    client.post("/api/todos", json={"title": "Task 1"})
    client.post("/api/todos", json={"title": "Task 2"})
    r = client.get("/api/todos")
    assert r.status_code == 200
    assert len(r.json()) >= 2


def test_get_todo_not_found(client):
    r = client.get("/api/todos/9999")
    assert r.status_code == 404


def test_update_todo(client):
    r = client.post("/api/todos", json={"title": "Original"})
    todo_id = r.json()["id"]
    r = client.put(f"/api/todos/{todo_id}", json={"status": "done"})
    assert r.status_code == 200
    assert r.json()["status"] == "done"


def test_delete_todo(client):
    r = client.post("/api/todos", json={"title": "To delete"})
    todo_id = r.json()["id"]
    r = client.delete(f"/api/todos/{todo_id}")
    assert r.status_code == 204
