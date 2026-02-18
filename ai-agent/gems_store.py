"""Persistent store for Gems (custom AI personas for specific tasks)."""
import json
import uuid
from pathlib import Path
from config import DATA_DIR

GEMS_FILE = DATA_DIR / "gems.json"


def _load() -> list:
    if not GEMS_FILE.exists():
        return []
    try:
        with open(GEMS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []


def _save(gems: list) -> None:
    GEMS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(GEMS_FILE, "w", encoding="utf-8") as f:
        json.dump(gems, f, indent=2, ensure_ascii=False)


def get_all() -> list:
    return _load()


def get_one(gem_id: str) -> dict | None:
    for g in _load():
        if g["id"] == gem_id:
            return g
    return None


def create(name: str, system_instruction: str) -> dict:
    gem_id = str(uuid.uuid4())[:8]
    gem = {
        "id": gem_id,
        "name": name,
        "systemInstruction": system_instruction,
    }
    gems = _load()
    gems.append(gem)
    _save(gems)
    return gem


def update(gem_id: str, name: str | None = None, system_instruction: str | None = None) -> bool:
    gems = _load()
    for g in gems:
        if g["id"] == gem_id:
            if name is not None:
                g["name"] = name
            if system_instruction is not None:
                g["systemInstruction"] = system_instruction
            _save(gems)
            return True
    return False


def delete(gem_id: str) -> bool:
    gems = [g for g in _load() if g["id"] != gem_id]
    if len(gems) == len(_load()):
        return False
    _save(gems)
    return True
