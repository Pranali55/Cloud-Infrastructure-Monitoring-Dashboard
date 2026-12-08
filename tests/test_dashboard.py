from fastapi.testclient import TestClient
from app.main import app
from app.services import monitor

def test_health():
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"

def test_demo_dashboard(monkeypatch):
    monkeypatch.setattr(monitor.settings, "demo_mode", True)
    with TestClient(app) as client:
        response = client.get("/api/dashboard")
        assert response.status_code == 200
        data = response.json()
        assert data["mode"] == "demo"
        assert data["summary"]["ec2_total"] == 3
        assert data["summary"]["s3_buckets"] == 2
