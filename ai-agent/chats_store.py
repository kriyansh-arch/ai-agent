"""Persistent store for chats (conversations with history)."""
import json
import uuid
from pathlib import Path
from datetime import datetime, timezone
from config import DATA_DIR

CHATS_FILE = DATA_DIR / "chats.json"


def _load() -> list:
    if not CHATS_FILE.exists():
        return []
    try:
        with open(CHATS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []


def _save(chats: list) -> None:
    CHATS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(CHATS_FILE, "w", encoding="utf-8") as f:
        json.dump(chats, f, indent=2, ensure_ascii=False)


def get_all() -> list:
    """List all chats, newest first."""
    chats = _load()
    return sorted(chats, key=lambda c: c.get("updatedAt", c.get("createdAt", "")), reverse=True)


def get_one(chat_id: str) -> dict | None:
    for c in _load():
        if c["id"] == chat_id:
            return c
    return None


def create(name: str = "New chat", gem_id: str = "") -> dict:
    chat_id = str(uuid.uuid4())[:8]
    now = datetime.now(timezone.utc).isoformat()
    chat = {
        "id": chat_id,
        "name": name,
        "gemId": gem_id or None,
        "messages": [],
        "createdAt": now,
        "updatedAt": now,
    }
    chats = _load()
    chats.append(chat)
    _save(chats)
    return chat


def update(chat_id: str, name: str | None = None, gem_id: str | None = None) -> bool:
    chats = _load()
    for c in chats:
        if c["id"] == chat_id:
            if name is not None:
                c["name"] = name
            if gem_id is not None:
                c["gemId"] = gem_id or None
            c["updatedAt"] = datetime.now(timezone.utc).isoformat()
            _save(chats)
            return True
    return False


def append_messages(chat_id: str, user_content: str, assistant_content: str) -> bool:
    chats = _load()
    for c in chats:
        if c["id"] == chat_id:
            c["messages"].append({"role": "user", "content": user_content})
            c["messages"].append({"role": "assistant", "content": assistant_content})
            c["updatedAt"] = datetime.now(timezone.utc).isoformat()
            _save(chats)
            return True
    return False


def delete(chat_id: str) -> bool:
    chats = [c for c in _load() if c["id"] != chat_id]
    if len(chats) == len(_load()):
        return False
    _save(chats)
    return True
