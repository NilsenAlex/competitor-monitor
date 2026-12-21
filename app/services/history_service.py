import json
import threading
import uuid
from datetime import datetime, timezone
from app.config import settings
from app.models import HistoryItem

_lock = threading.RLock()


def list_history() -> list[dict]:
    path = settings.resolved_history_file
    with _lock:
        if not path.exists():
            return []
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except (OSError, json.JSONDecodeError):
            return []


def add_history(kind: str, input_preview: str, result: dict, competitor_name: str | None = None) -> dict:
    path = settings.resolved_history_file
    path.parent.mkdir(parents=True, exist_ok=True)
    item = HistoryItem(
        id=uuid.uuid4().hex,
        created_at=datetime.now(timezone.utc),
        kind=kind, competitor_name=competitor_name,
        input_preview=input_preview[:280], result=result,
    ).model_dump(mode="json")
    with _lock:
        existing = list_history()
        existing.insert(0, item)
        path.write_text(json.dumps(existing[:settings.max_history_items], ensure_ascii=False, indent=2), encoding="utf-8")
    return item


def clear_history() -> None:
    path = settings.resolved_history_file
    with _lock:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("[]", encoding="utf-8")
