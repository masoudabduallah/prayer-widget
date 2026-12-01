#!/usr/bin/env python3
import subprocess
from pathlib import Path

def notify(title, message):
    try:
        subprocess.Popen([
            "notify-send", "--app-name=مواقيت الصلاة",
            "--icon=appointment-soon", title, message
        ])
    except FileNotFoundError:
        pass

def play_sound(sound_file):
    path = Path(sound_file)
    if not path.is_file():
        return
    for player in ("paplay", "pw-play", "aplay"):
        try:
            subprocess.Popen([player, str(path)],
                             stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
            return
        except FileNotFoundError:
            continue

def send_prayer_alert(prayer_name, when_text, cfg, before=False):
    if not cfg.get("notifications_enabled", True):
        return
    if before:
        title = f"اقترب وقت صلاة {prayer_name}"
        message = f"باقي على الصلاة {cfg.get('before_minutes', 10)} دقائق · {when_text}"
    else:
        title = f"حان الآن وقت صلاة {prayer_name}"
        message = f"موعد الصلاة: {when_text}"
    notify(title, message)
    if cfg.get("sound_enabled", True):
        play_sound(cfg.get("sound_file", ""))
