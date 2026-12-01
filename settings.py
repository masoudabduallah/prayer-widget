#!/usr/bin/env python3
import json
from pathlib import Path

BASE_DIR = Path("/config/prayer-widget")
SETTINGS_FILE = BASE_DIR / "settings.json"
DEFAULTS = {
    "city": "Riyadh",
    "country": "Saudi Arabia",
    "timezone": "Asia/Riyadh",
    "method": 4,
    "school": 0,
    "dark_mode": True,
    "notifications_enabled": False,
    "before_minutes": 10,
    "adhan_notification": False,
    "sound_enabled": False,
    "sound_file": str(BASE_DIR / "sounds/notification.ogg"),
    "refresh_minutes": 30
}

def load_settings():
    SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not SETTINGS_FILE.exists():
        save_settings(DEFAULTS)
    try:
        return {**DEFAULTS, **json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))}
    except Exception:
        return DEFAULTS.copy()

def save_settings(data):
    SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
    merged = {**DEFAULTS, **data}
    SETTINGS_FILE.write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")
    return merged
