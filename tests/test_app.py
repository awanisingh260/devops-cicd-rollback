import pytest

from app.app import create_app


@pytest.fixture
def client(monkeypatch):
    monkeypatch.delenv("SIMULATE_FAILURE", raising=False)
    return create_app().test_client()


def test_home_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Student Task Tracker" in response.data


def test_health_is_healthy(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"


def test_health_reports_failure(client, monkeypatch):
    monkeypatch.setenv("SIMULATE_FAILURE", "true")
    assert client.get("/health").status_code == 500


def test_add_task(client):
    response = client.post("/api/tasks", json={"title": "Learn Jenkins"})
    assert response.status_code == 201
    assert "Learn Jenkins" in client.get("/api/tasks").get_json()["tasks"]


@pytest.mark.parametrize("body", [{}, {"title": "   "}, {"title": 5}, ["x"]])
def test_invalid_task_is_rejected(client, body):
    assert client.post("/api/tasks", json=body).status_code == 400


def test_form_adds_task(client):
    response = client.post("/add", data={"title": "Push to GitHub"})
    assert b"Push to GitHub" in response.data
