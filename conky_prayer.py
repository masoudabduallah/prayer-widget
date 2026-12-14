
#!/usr/bin/env python3
"""Conky interface for the existing XFCE prayer application."""

import sys
from pathlib import Path

BASE_DIR = Path("/config/prayer-widget")
sys.path.insert(0, str(BASE_DIR))

from prayer import (
    PRAYERS,
    get_state,
    format_time,
    format_duration,
    hijri_date,
)

GREEN = "8FC7A0"
GOLD = "E8C77C"
WHITE = "E8EFEA"
MUTED = "92A398"
YELLOW = "D9A726"


def main():
    state = get_state()
    cfg = state["today_data"]
    now = state["now"]

    prev_key, prev_name, prev_dt = state["previous"]
    next_key, next_name, next_dt = state["next"]

    elapsed = state["elapsed"]
    remaining = state["remaining"]

    print("${font Noto Sans Arabic:size=16:bold}"
          "${color " + GREEN + "}مواقيت الصلاة${color}${font}")

    print("${color " + MUTED + "}" +
          f'{__import__("prayer").get_config()[0]["city"]} · '
          f'{__import__("prayer").get_config()[0]["country"]}' +
          "${color}")

    print("${color " + MUTED + "}" +
          hijri_date(cfg) + "${color}")

    print("${color " + GREEN + "}" +
          "────────────────────────${color}")

    if state["active"]:
        title = "حان وقت صلاة " + prev_name
        countdown = "مضى " + format_duration(elapsed)
        prayer_time = format_time(prev_dt)
    else:
        title = "الصلاة القادمة"
        countdown = format_duration(remaining)
        prayer_time = format_time(next_dt)

    print("${font Noto Sans Arabic:size=12:bold}"
          "${color " + WHITE + "}" + title + "${color}${font}")

    print("${font Noto Sans Arabic:size=25:bold}"
          "${color " + GOLD + "}" + countdown + "${color}${font}")

    print("${font Noto Sans Arabic:size=10}"
          "${color " + MUTED + "}" +
          "موعد الصلاة: " + prayer_time +
          "${color}${font}")

    print("${color " + GREEN + "}" +
          "────────────────────────${color}")

    for key, name in PRAYERS:
        raw = cfg["timings"][key].split()[0]
        hour, minute = map(int, raw.split(":")[:2])

        from datetime import datetime, time

        dt = datetime.combine(
            now.date(),
            time(hour, minute),
            tzinfo=now.tzinfo
        )

        if key == prev_key and state["active"] and dt.date() == prev_dt.date():
            color = GREEN
            status = "حان وقتها"
        elif key == next_key and dt.date() == next_dt.date():
            color = GOLD
            status = "القادمة"
        elif dt < now:
            color = MUTED
            status = "تمت"
        else:
            color = WHITE
            status = ""

        print(
            "${font Noto Sans Arabic:size=11}"
            "${color " + color + "}" +
            name + "     " +
            format_time(dt) +
            ("   " + status if status else "") +
            "${color}${font}"
        )

    print("${color " + GREEN + "}" +
          "────────────────────────${color}")

    print("${font Noto Sans Arabic:size=9}"
          "${color " + MUTED + "}" +
          now.strftime("%H:%M:%S") +
          "${color}${font}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("${color FF6666}تعذر تحميل مواقيت الصلاة${color}")
        print(str(exc))
