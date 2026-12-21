import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "desktop"))
from api_client import APIClient  # noqa: E402


def test_desktop_client_sets_image_mime(tmp_path):
    image_path = tmp_path / "mock.png"
    image_path.write_bytes(b"sample")
    client = APIClient()
    captured = {}

    def fake_json(method, endpoint, **kwargs):
        captured.update(kwargs)
        return {"ok": True}

    client._json = fake_json
    assert client.analyze_image(str(image_path), "Buck") == {"ok": True}
    filename, file_handle, mime_type = captured["files"]["file"]
    assert filename == "mock.png"
    assert mime_type == "image/png"
    file_handle.close()
    assert captured["data"]["competitor_name"] == "Buck"
