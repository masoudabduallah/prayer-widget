
#!/usr/bin/env python3
"""Minimal transparent Arabic prayer desktop widget."""

import sys
import gi
import cairo

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, GLib, Pango

BASE_DIR = "/config/prayer-widget"
sys.path.insert(0, BASE_DIR)

from prayer import (
    PRAYERS,
    get_state,
    format_time,
    format_duration,
)


CSS = b"""
window {
    background-color: transparent;
    background-image: none;
    box-shadow: none;
    color: #EEEEEE;
    font-family: 'Noto Sans Arabic', 'Noto Sans', sans-serif;
}

#main {
    background-color: transparent;
    background-image: none;
    border: none;
    box-shadow: none;
    padding: 3px;
}

/* Upcoming prayer card */
#hero {
    background-color: rgba(20, 25, 23, 0.86);
    background-image: none;
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 12px;
    box-shadow: none;
    padding: 10px 13px;
}

#hero-kicker {
    color: #C5B88F;
    font-size: 10px;
}

#hero-name {
    color: #FFFFFF;
    font-size: 19px;
    font-weight: bold;
}

#hero-count {
    color: #E8C879;
    font-size: 21px;
    font-weight: bold;
}

#hero-time {
    color: #C3C8C4;
    font-size: 10px;
}

/* Prayer list */
#prayer-list {
    background-color: transparent;
    background-image: none;
    border: none;
    box-shadow: none;
    padding: 3px 0;
}

/* Individual prayer boxes */
.prayer-row {
    background-color: rgba(20, 25, 23, 0.76);
    background-image: none;
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 7px;
    padding: 5px 9px;
}

.prayer-name {
    color: #F4F4F4;
    font-size: 11px;
}

.prayer-time {
    color: #F4F4F4;
    font-size: 11px;
    font-weight: bold;
}

.prayer-name.next,
.prayer-time.next {
    color: #E8C879;
    font-weight: bold;
}

.prayer-name.active,
.prayer-time.active {
    color: #A8D5AD;
    font-weight: bold;
}
"""


class PrayerDesktopWidget(Gtk.Window):

    def __init__(self):
        super().__init__(title="مواقيت الصلاة")

        # Enable RGBA transparency
        self.set_app_paintable(True)

        screen = self.get_screen()
        visual = screen.get_rgba_visual()

        if visual is not None:
            self.set_visual(visual)

        self.set_decorated(False)
        self.set_resizable(False)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.set_keep_below(True)
        self.stick()
        self.set_type_hint(Gdk.WindowTypeHint.NORMAL)
        self.set_accept_focus(False)

        self.set_default_size(210, -1)
        self.set_direction(Gtk.TextDirection.RTL)

        self.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)

        self.load_css()
        self.build_ui()

        self.connect("draw", self.on_draw)
        self.connect("button-press-event", self.on_mouse_press)
        self.connect("realize", self.position_window)

        self.update_view()
        GLib.timeout_add_seconds(1, self.update_view)

    # -----------------------------
    # TRANSPARENT WINDOW
    # -----------------------------

    def on_draw(self, widget, cr):
        cr.set_operator(cairo.OPERATOR_CLEAR)
        cr.paint()
        cr.set_operator(cairo.OPERATOR_OVER)
        return False

    # -----------------------------
    # STYLE
    # -----------------------------

    def load_css(self):
        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)

        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

    # -----------------------------
    # HELPERS
    # -----------------------------

    def label(self, text="", css=None, align=1.0):
        widget = Gtk.Label(label=text)
        widget.set_xalign(align)
        widget.set_direction(Gtk.TextDirection.RTL)
        widget.set_line_wrap(True)
        widget.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)

        if css:
            widget.set_name(css)

        return widget

    # -----------------------------
    # USER INTERFACE
    # -----------------------------

    def build_ui(self):

        self.main = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=5
        )
        self.main.set_name("main")
        self.add(self.main)

        # Upcoming prayer card
        self.hero = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=4
        )
        self.hero.set_name("hero")

        self.hero_kicker = self.label(
            "الصلاة القادمة", "hero-kicker"
        )

        self.hero_name = self.label(
            "الفجر", "hero-name"
        )

        self.hero_count = self.label(
            "00:00:00", "hero-count"
        )

        self.hero_time = self.label(
            "موعد الصلاة: --:--", "hero-time"
        )

        self.hero.pack_start(
            self.hero_kicker, False, False, 0
        )
        self.hero.pack_start(
            self.hero_name, False, False, 0
        )
        self.hero.pack_start(
            self.hero_count, False, False, 0
        )
        self.hero.pack_start(
            self.hero_time, False, False, 0
        )

        self.main.pack_start(
            self.hero, False, False, 0
        )

        # Prayer list container
        self.prayer_list = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=4
        )
        self.prayer_list.set_name("prayer-list")

        # Narrow the list from both sides
        self.prayer_list.set_margin_start(12)
        self.prayer_list.set_margin_end(12)

        self.prayer_rows = {}

        for key, name in PRAYERS:

            row = Gtk.Box(
                orientation=Gtk.Orientation.HORIZONTAL,
                spacing=8
            )
            row.get_style_context().add_class("prayer-row")

            prayer_name = self.label(
                name, "prayer-name"
            )

            prayer_time = self.label(
                "--:--", "prayer-time", 0.0
            )

            row.pack_start(
                prayer_name, True, True, 0
            )

            row.pack_end(
                prayer_time, False, False, 0
            )

            self.prayer_list.pack_start(
                row, False, False, 0
            )

            self.prayer_rows[key] = {
                "name": prayer_name,
                "time": prayer_time,
            }

        self.main.pack_start(
            self.prayer_list, False, False, 0
        )

    # -----------------------------
    # WINDOW POSITION
    # -----------------------------

    def position_window(self, *_):

        display = Gdk.Display.get_default()
        monitor = display.get_primary_monitor()

        if monitor is None:
            return

        geometry = monitor.get_geometry()
        width, height = self.get_size()

        x = geometry.x + geometry.width - width - 20
        y = geometry.y + 25

        self.move(x, y)

    def on_mouse_press(self, widget, event):

        if event.button == 1:
            self.begin_move_drag(
                event.button,
                int(event.x_root),
                int(event.y_root),
                event.time
            )
            return True

        return False

    # -----------------------------
    # LIVE UPDATE
    # -----------------------------

    def update_view(self):

        try:
            state = get_state()

            now = state["now"]

            prev_key, prev_name, prev_dt = state["previous"]
            next_key, next_name, next_dt = state["next"]

            elapsed = state["elapsed"]
            remaining = state["remaining"]

            if state["active"]:

                self.hero_kicker.set_text(
                    "حان وقت الصلاة"
                )

                self.hero_name.set_text(prev_name)

                self.hero_count.set_text(
                    "مضى " + format_duration(elapsed)
                )

                self.hero_time.set_text(
                    "وقت الصلاة: " + format_time(prev_dt)
                )

            else:

                self.hero_kicker.set_text(
                    "الصلاة القادمة"
                )

                self.hero_name.set_text(next_name)

                self.hero_count.set_text(
                    format_duration(remaining)
                )

                self.hero_time.set_text(
                    "موعد الصلاة: " + format_time(next_dt)
                )

            today_events = {
                key: dt
                for key, _, dt in state["events"]
                if dt.date() == now.date()
            }

            for key, name in PRAYERS:

                item = self.prayer_rows[key]

                name_context = (
                    item["name"].get_style_context()
                )

                time_context = (
                    item["time"].get_style_context()
                )

                for context in (
                    name_context,
                    time_context
                ):
                    context.remove_class("next")
                    context.remove_class("active")

                dt = today_events.get(key)

                if dt is None:
                    continue

                item["time"].set_text(format_time(dt))

                if (
                    key == prev_key
                    and state["active"]
                    and dt.date() == prev_dt.date()
                ):
                    name_context.add_class("active")
                    time_context.add_class("active")

                elif (
                    key == next_key
                    and dt.date() == next_dt.date()
                ):
                    name_context.add_class("next")
                    time_context.add_class("next")

        except Exception as exc:

            self.hero_kicker.set_text(
                "تعذر تحديث المواقيت"
            )

            self.hero_name.set_text(str(exc))

        return True


if __name__ == "__main__":

    widget = PrayerDesktopWidget()
    widget.show_all()

    Gtk.main()
