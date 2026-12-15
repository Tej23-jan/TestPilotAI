
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_scan_rejects_localhost():
    response = client.post(
        "/api/v1/scan",
        json={"url": "http://localhost"}
    )

    assert response.status_code == 400
