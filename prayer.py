
#!/usr/bin/env python3
"""XFCE prayer times: AlAdhan API, elapsed/remaining state and Genmon output."""
import sys
import html
import json
import time as system_time
import urllib.parse
import urllib.request
import subprocess
from datetime import datetime, date, time, timedelta
from pathlib import Path

from settings import BASE_DIR, load_settings

CACHE_DIR = BASE_DIR / "cache"
PRAYERS = [
    ("Fajr", "الفجر"),
    ("Dhuhr", "الظهر"),
    ("Asr", "العصر"),
    ("Maghrib", "المغرب"),
    ("Isha", "العشاء"),
]
ACTIVE_WINDOW_MINUTES = 20
YELLOW_THRESHOLD_MINUTES = 30
RED_THRESHOLD_MINUTES = 10


def get_config():
    cfg = load_settings()
    from zoneinfo import ZoneInfo
    return cfg, ZoneInfo(cfg["timezone"])


def now_local():
    _, tz = get_config()
    return datetime.now(tz)


def get_theme_text_color():
    """Choose text color based on the current XFCE theme name."""
    try:
        result = subprocess.run(
            ["xfconf-query", "-c", "xsettings", "-p", "/Net/ThemeName"],
            capture_output=True,
            text=True,
            timeout=2
        )

        theme = result.stdout.strip().lower()
        dark_keywords = ("dark", "black", "night")

        if any(word in theme for word in dark_keywords):
            return "#FFFFFF"

        return "#000000"

    except Exception:
        return "#FFFFFF"


def get_day(day):
    cfg, _ = get_config()
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_tag = "{}-{}-m{}-s{}".format(
        cfg["city"], cfg["country"], cfg["method"], cfg["school"]
    ).replace("/", "_").replace(" ", "_")
    cache_file = CACHE_DIR / f"{day.isoformat()}-{cache_tag}.json"

    if cache_file.exists():
        try:
            cached = json.loads(cache_file.read_text(encoding="utf-8"))
            if datetime.now().timestamp() - cached["fetched_at"] < 43200:
                return cached["data"]
        except Exception:
            pass

    params = urllib.parse.urlencode({
        "city": cfg["city"],
        "country": cfg["country"],
        "method": cfg["method"],
        "school": cfg["school"]
    })
    url = (
        f"https://api.aladhan.com/v1/timingsByCity/"
        f"{day.strftime('%d-%m-%Y')}?{params}"
    )
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "XFCE-Prayer-Widget/3.0"}
    )

    try:
        with urllib.request.urlopen(request, timeout=12) as response:
            result = json.loads(response.read().decode("utf-8"))

        if result.get("code") != 200:
            raise RuntimeError(result.get("status", "Prayer API error"))

        data = result["data"]
        cache_file.write_text(
            json.dumps({
                "fetched_at": datetime.now().timestamp(),
                "data": data
            }, ensure_ascii=False),
            encoding="utf-8"
        )
        return data

    except Exception:
        if cache_file.exists():
            try:
                return json.loads(
                    cache_file.read_text(encoding="utf-8")
                )["data"]
            except Exception:
                pass
        raise


def prayer_datetime(data, prayer, day):
    _, tz = get_config()
    raw = data["timings"][prayer].split()[0]
    hour, minute = map(int, raw.split(":")[:2])
    return datetime.combine(day, time(hour, minute), tzinfo=tz)


def format_time(dt):
    return dt.strftime("%I:%M %p").replace(
        "AM", "ص"
    ).replace("PM", "م").lstrip("0")


def format_duration(seconds, include_seconds=True):
    seconds = max(0, int(seconds))
    days, seconds = divmod(seconds, 86400)
    hours, seconds = divmod(seconds, 3600)
    minutes, secs = divmod(seconds, 60)

    parts = []

    if days:
        parts.append(f"{days} يوم")

    if hours:
        parts.append(f"{hours} س")

    if minutes or hours or days:
        parts.append(f"{minutes:02d} د")
    elif minutes:
        parts.append(f"{minutes} د")

    if include_seconds and not days:
        parts.append(f"{secs:02d} ث")

    return " ".join(parts) if parts else "أقل من دقيقة"


def format_countdown(delta):
    return format_duration(delta.total_seconds())


def hijri_date(data):
    h = data["date"]["hijri"]
    return f'{h["day"]} {h["month"]["ar"]} {h["year"]} هـ'


def get_day_events(day):
    data = get_day(day)
    return [
        (key, name, prayer_datetime(data, key, day))
        for key, name in PRAYERS
    ]


def get_state(now=None):
    now = now or now_local()
    today_data = get_day(now.date())
    events = []

    for offset in (-1, 0, 1):
        day = now.date() + timedelta(days=offset)
        events.extend(get_day_events(day))

    events.sort(key=lambda item: item[2])

    previous = [event for event in events if event[2] <= now]
    upcoming = [event for event in events if event[2] > now]

    if not previous or not upcoming:
        raise RuntimeError("لم أتمكن من تحديد الصلاة السابقة والقادمة")

    prev_event = previous[-1]
    next_event = upcoming[0]

    elapsed = max(
        0, (now - prev_event[2]).total_seconds()
    )
    remaining = max(
        0, (next_event[2] - now).total_seconds()
    )

    active = elapsed < ACTIVE_WINDOW_MINUTES * 60

    return {
        "now": now,
        "today_data": today_data,
        "previous": prev_event,
        "next": next_event,
        "elapsed": elapsed,
        "remaining": remaining,
        "active": active,
        "progress": min(
            1.0,
            max(0.0, elapsed / max(1, elapsed + remaining))
        ),
        "events": events,
    }


def get_schedule():
    state = get_state()
    _, name, dt = state["next"]

    return (
        state["today_data"],
        name,
        dt,
        format_countdown(dt - state["now"]),
        state["now"]
    )


def get_week():
    today = now_local().date()
    return [
        (today + timedelta(days=i), get_day(today + timedelta(days=i)))
        for i in range(7)
    ]


def current_interval_progress(now=None):
    return get_state(now)["progress"]


def genmon_output():
    state = get_state()
    cfg, _ = get_config()

    now = state["now"]
    prev_key, prev_name, prev_dt = state["previous"]
    next_key, next_name, next_dt = state["next"]

    elapsed = state["elapsed"]
    remaining = state["remaining"]

    if state["active"]:
        label = (
            f"🕌 {prev_name} · مضى "
            f"{format_duration(elapsed, include_seconds=False)}"
        )
        color = "#0B57A4"
        state_text = f"حان وقت صلاة {prev_name}"

    else:
        label = (
            f"🕌 {next_name} · باقي "
            f"{format_duration(remaining, include_seconds=False)}"
        )

        if remaining < RED_THRESHOLD_MINUTES * 60:
            color = (
                "#FF0000"
                if int(system_time.time()) % 2 == 0
                else "#5D3737"
            )

        elif remaining < YELLOW_THRESHOLD_MINUTES * 60:
            color = (
                "#D9A726"
                if int(system_time.time()) % 4 < 2
                else "#756B3D"
            )

        else:
            color = get_theme_text_color()

        state_text = f"الصلاة القادمة: {next_name}"

    tooltip = (
        f'{cfg["city"]} · {cfg["country"]}\n'
        f'{state_text}\n'
        f'الصلاة السابقة: {prev_name} · مضى {format_duration(elapsed)}\n'
        f'الصلاة القادمة: {next_name} · باقي {format_duration(remaining)}\n'
        f'موعد القادمة: {format_time(next_dt)}'
    )

    click = f"python3 {BASE_DIR / 'prayer.py'} --popup"

    print(
        f"<txt><span foreground='{color}' weight='bold'>"
        f"{html.escape(label)}</span></txt>"
    )
    print(f"<txtclick>{html.escape(click)}</txtclick>")
    print(f"<tool>{html.escape(tooltip)}</tool>")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--popup":
        subprocess.Popen([
            "/usr/bin/python3",
            str(BASE_DIR / "popup.py")
        ])
    else:
        try:
            genmon_output()
        except Exception as exc:
            print("<txt>🕌 مواقيت الصلاة</txt>")
            print(f"<tool>{html.escape(str(exc))}</tool>")
