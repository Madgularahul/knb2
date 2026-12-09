import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Use an isolated SQLite test database before importing app
os.environ["DATABASE_URL"] = "sqlite:///./test_taskflow_v2.db"

from app.database import Base, get_db
from app.main import app

TEST_DB_URL = "sqlite:///./test_taskflow_v2.db"
engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="module", autouse=True)
def setup_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    if os.path.exists("./test_taskflow_v2.db"):
        os.remove("./test_taskflow_v2.db")


client = TestClient(app)


def test_health_and_auth_flow():
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"

    # Unauthenticated request should fail with 401
    unauth = client.get("/api/auth/me")
    assert unauth.status_code == 401

    # Register user
    reg = client.post(
        "/api/auth/register",
        json={"name": "Alice FastAPI", "email": "alice@v2.dev", "password": "password123"},
    )
    assert reg.status_code == 201
    data = reg.json()
    assert "token" in data
    assert data["user"]["email"] == "alice@v2.dev"

    # Duplicate email should return 400
    dup = client.post(
        "/api/auth/register",
        json={"name": "Alice Dup", "email": "alice@v2.dev", "password": "password123"},
    )
    assert dup.status_code == 400

    # Login
    login = client.post(
        "/api/auth/login",
        json={"email": "alice@v2.dev", "password": "password123"},
    )
    assert login.status_code == 200
    token = login.json()["token"]

    # Profile check
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["name"] == "Alice FastAPI"


def test_boards_and_tasks_drag_and_drop():
    login = client.post(
        "/api/auth/login",
        json={"email": "alice@v2.dev", "password": "password123"},
    )
    token = login.json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create board
    b_res = client.post(
        "/api/boards",
        json={"title": "FastAPI Sprint", "description": "v2 backend"},
        headers=headers,
    )
    assert b_res.status_code == 201
    board_id = b_res.json()["id"]

    # Create two tasks in todo
    t1 = client.post(
        "/api/tasks",
        json={"title": "Task 1", "priority": "High", "column_id": "todo", "board_id": board_id},
        headers=headers,
    )
    assert t1.status_code == 201
    assert t1.json()["order"] == 0
    t1_id = t1.json()["id"]

    t2 = client.post(
        "/api/tasks",
        json={"title": "Task 2", "priority": "Low", "column_id": "todo", "board_id": board_id},
        headers=headers,
    )
    assert t2.status_code == 201
    assert t2.json()["order"] == 1
    t2_id = t2.json()["id"]

    # Move Task 1 from todo to inprogress
    move_res = client.patch(
        f"/api/tasks/{t1_id}/move",
        json={"destination_column_id": "inprogress", "new_order": 0},
        headers=headers,
    )
    assert move_res.status_code == 200
    assert move_res.json()["column_id"] == "inprogress"
    assert move_res.json()["order"] == 0

    # Verify board detail shows Task 1 in inprogress and Task 2 re-indexed to 0 in todo
    detail = client.get(f"/api/boards/{board_id}", headers=headers)
    assert detail.status_code == 200
    tasks = detail.json()["tasks"]
    assert len(tasks) == 2
    by_id = {t["id"]: t for t in tasks}
    assert by_id[t1_id]["column_id"] == "inprogress"
    assert by_id[t2_id]["column_id"] == "todo"
    assert by_id[t2_id]["order"] == 0

    # Update task
    upd = client.put(
        f"/api/tasks/{t1_id}",
        json={"title": "Task 1 Updated", "priority": "Medium"},
        headers=headers,
    )
    assert upd.status_code == 200
    assert upd.json()["title"] == "Task 1 Updated"

    # Delete task
    del_t = client.delete(f"/api/tasks/{t1_id}", headers=headers)
    assert del_t.status_code == 200

    # Archive board
    del_b = client.delete(f"/api/boards/{board_id}", headers=headers)
    assert del_b.status_code == 200
    assert client.get(f"/api/boards/{board_id}", headers=headers).status_code == 404
