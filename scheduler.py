#!/usr/bin/env python3
"""Background notification scheduler. Run once per desktop login."""
import json
import os
import time
from datetime import timedelta
from pathlib import Path

from settings import BASE_DIR, load_settings
from prayer import get_day_events, now_local, format_time
from notifications import send_prayer_alert

STATE_FILE = BASE_DIR / "cache/notification-state.json"
LOCK_FILE = BASE_DIR / "cache/scheduler.lock"

def already_sent(state, key):
    return state.get(key) is True

def mark_sent(state, key):
    state[key] = True

def main():
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    (BASE_DIR / "cache").mkdir(parents=True, exist_ok=True)

    # Simple PID lock prevents duplicate scheduler instances.
    if LOCK_FILE.exists():
        try:
            pid = int(LOCK_FILE.read_text().strip())
            os.kill(pid, 0)
            print("Prayer scheduler already running.")
            return
        except Exception:
            LOCK_FILE.unlink(missing_ok=True)
    LOCK_FILE.write_text(str(os.getpid()))

    try:
        while True:
            cfg = load_settings()
            now = now_local()
            try:
                events = get_day_events(now.date())
                state = {}
                if STATE_FILE.exists():
                    state = json.loads(STATE_FILE.read_text(encoding="utf-8"))

                for key, name, prayer_dt in events:
                    stamp = prayer_dt.strftime("%Y-%m-%d-%H:%M")
                    before_key = f"{stamp}-before"
                    prayer_key = f"{stamp}-prayer"
                    seconds = (prayer_dt - now).total_seconds()
                    before_minutes = max(1, int(cfg.get("before_minutes", 10)))
                    seconds_until_pre_alert = seconds - (before_minutes * 60)

                    if 0 < seconds_until_pre_alert <= 35 and not already_sent(state, before_key):
                        send_prayer_alert(name, format_time(prayer_dt), cfg, before=True)
                        mark_sent(state, before_key)

                    if -60 <= seconds <= 0 and not already_sent(state, prayer_key):
                        if cfg.get("adhan_notification", True):
                            send_prayer_alert(name, format_time(prayer_dt), cfg, before=False)
                        mark_sent(state, prayer_key)

                # Keep only recent keys to avoid unlimited growth.
                cutoff = (now.date() - timedelta(days=2)).strftime("%Y-%m-%d")
                state = {k: v for k, v in state.items() if k[:10] >= cutoff}
                STATE_FILE.write_text(json.dumps(state), encoding="utf-8")
            except Exception as exc:
                print(f"Prayer scheduler: {exc}")
            time.sleep(30)
    finally:
        LOCK_FILE.unlink(missing_ok=True)

if __name__ == "__main__":
    main()
