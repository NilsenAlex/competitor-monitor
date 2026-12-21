import mimetypes
from pathlib import Path
import requests


class APIClient:
    def __init__(self, base_url: str = "http://127.0.0.1:8000", timeout: int = 90):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _json(self, method: str, path: str, **kwargs):
        try:
            response = requests.request(method, self.base_url + path, timeout=self.timeout, **kwargs)
        except requests.RequestException as exc:
            raise RuntimeError(f"Не удалось связаться с backend {self.base_url}. Сначала запустите run.py.\n{exc}") from exc
        try:
            data = response.json()
        except ValueError:
            data = {"detail": response.text[:1000]}
        if not response.ok:
            raise RuntimeError(data.get("detail", f"HTTP {response.status_code}"))
        return data

    def analyze_text(self, text: str, competitor: str = ""):
        return self._json("POST", "/analyze_text", json={"text": text, "competitor_name": competitor or None})

    def analyze_image(self, path: str, competitor: str = ""):
        file_path = Path(path)
        mime_type = {
            ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
            ".webp": "image/webp", ".gif": "image/gif",
        }.get(file_path.suffix.lower()) or mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
        if mime_type not in {"image/png", "image/jpeg", "image/webp", "image/gif"}:
            raise RuntimeError("Выберите файл PNG, JPEG, WEBP или GIF.")
        with file_path.open("rb") as image:
            upload = (file_path.name, image, mime_type)
            return self._json("POST", "/analyze_image", files={"file": upload}, data={"competitor_name": competitor})

    def parse_url(self, url: str, competitor: str = ""):
        return self._json("POST", "/parse_demo", json={"url": url, "competitor_name": competitor or None})

    def history(self):
        return self._json("GET", "/history").get("items", [])
