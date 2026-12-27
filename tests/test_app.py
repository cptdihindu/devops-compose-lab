
import os

import psycopg
import pytest

import app as app_module


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setitem(
        app_module.app.config, "TESTING", True
    )
    return app_module.app.test_client()


@pytest.fixture
def db_client(client):
    assert os.getenv("DB_NAME") == "ci_lab"
    assert os.getenv("DB_HOST") == "127.0.0.1"
    assert os.getenv("DB_USER") == "ci_user"
    return client


def test_home_get(db_client):
    response = db_client.get("/")

    assert response.status_code == 200
    assert response.json["application"] == "Docker Compose Lab"
    assert isinstance(response.json["visits"], int)
    assert response.json["visits"] >= 0


def test_post_increments_visits(db_client):
    before = db_client.get("/")
    assert before.status_code == 200
    initial_count = before.json["visits"]

    response = db_client.post("/")
    assert response.status_code == 200
    assert response.json["visits"] == initial_count + 1

    after = db_client.get("/")
    assert after.status_code == 200
    assert after.json["visits"] == initial_count + 1


def test_health_healthy(db_client):
    response = db_client.get("/health")

    assert response.status_code == 200
    assert response.json == {"status": "healthy"}


def test_health_unhealthy(client, monkeypatch):
    def broken_connection():
        raise psycopg.OperationalError(
            "Simulated database failure"
        )

    monkeypatch.setattr(
        app_module, "connect_db", broken_connection
    )

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json == {"status": "unhealthy"}
