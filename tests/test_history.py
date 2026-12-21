from app.config import settings
from app.services.history_service import add_history, list_history, clear_history


def test_history_is_capped_at_ten(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "history_file", str(tmp_path / "history.json"))
    monkeypatch.setattr(settings, "max_history_items", 10)
    clear_history()
    for i in range(12):
        add_history("text", f"Запрос {i}", {"i": i})
    records = list_history()
    assert len(records) == 10
    assert records[0]["input_preview"] == "Запрос 11"
    assert records[-1]["input_preview"] == "Запрос 2"
