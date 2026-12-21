from fastapi.testclient import TestClient
from app.main import app
from app.config import settings
from app.models import CompetitiveAnalysis, ImageAnalysis


def test_text_endpoint_and_history(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "history_file", str(tmp_path / "history.json"))
    monkeypatch.setattr(settings, "max_history_items", 10)
    monkeypatch.setattr("app.main.ai_service.analyze_text", lambda text, competitor_name=None: CompetitiveAnalysis(
        summary="Демо", strengths=["ясный оффер"], design_score=7, animation_potential=8
    ))
    client = TestClient(app)
    response = client.post("/analyze_text", json={"text": "Достаточно длинный демонстрационный текст для анализа"})
    assert response.status_code == 200
    assert response.json()["design_score"] == 7
    assert response.json()["animation_potential"] == 8
    assert len(client.get("/history").json()["items"]) == 1


def test_image_endpoint_rejects_non_image():
    client = TestClient(app)
    response = client.post("/analyze_image", files={"file": ("bad.txt", b"not-an-image", "text/plain")})
    assert response.status_code == 415


def test_competitor_seed_has_five_entries():
    data = TestClient(app).get("/competitors").json()
    assert len(data) == 5
    assert all(item.get("url", "").startswith("https://") for item in data)
