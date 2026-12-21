"""Local smoke tests for NOVA API; does not call paid external services."""
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

def test_design_brief():
    r = client.post("/design-brief", json={
        "prompt": "Modern two-floor home with garden",
        "building_type": "Villa",
        "floors": "2"
    })
    assert r.status_code == 200
    assert r.json()["status"] == "Brief created."

def test_basic_glb_model():
    r = client.post("/generate-3d-model", json={
        "prompt": "Modern two-floor home with garden",
        "building_type": "Villa",
        "floors": "2"
    })
    assert r.status_code == 200
    body = r.json()
    assert body["format"] == "glb"
    assert body["model_base64"]
