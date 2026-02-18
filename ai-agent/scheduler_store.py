"""Persistent store for scheduled daily messages (survives restarts)."""
import json
from pathlib import Path
from config import DATA_DIR

SCHEDULES_FILE = DATA_DIR / "schedules.json"


def _load() -> list:
    if not SCHEDULES_FILE.exists():
        return []
    try:
        with open(SCHEDULES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []


def _save(schedules: list) -> None:
    SCHEDULES_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(SCHEDULES_FILE, "w", encoding="utf-8") as f:
        json.dump(schedules, f, indent=2, ensure_ascii=False)


def get_all() -> list:
    return _load()


def add(platform: str, target: str, time_utc: str, message_template: str = "", use_ai: bool = True) -> dict:
    """
    Add a scheduled message.
    platform: 'discord' | 'whatsapp'
    target: Discord user ID or WhatsApp number (e.g. whatsapp:+1234567890)
    time_utc: "HH:MM" in UTC
    message_template: optional fixed text; if empty and use_ai=True, AI generates daily message
    """
    schedules = _load()
    entry = {
        "id": str(len(schedules) + 1),
        "platform": platform,
        "target": target,
        "time_utc": time_utc,
        "message_template": message_template,
        "use_ai": use_ai,
        "enabled": True,
    }
    # Ensure unique id
    ids = {s["id"] for s in schedules}
    while entry["id"] in ids:
        entry["id"] = str(int(entry["id"]) + 1)
        ids.add(entry["id"])
    schedules.append(entry)
    _save(schedules)
    return entry


def remove(schedule_id: str) -> bool:
    schedules = [s for s in _load() if s["id"] != schedule_id]
    if len(schedules) == len(_load()):
        return False
    _save(schedules)
    return True


def toggle(schedule_id: str, enabled: bool) -> bool:
    schedules = _load()
    for s in schedules:
        if s["id"] == schedule_id:
            s["enabled"] = enabled
            _save(schedules)
            return True
    return False
