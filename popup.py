
#!/usr/bin/env python3
"""Modern responsive GTK3 prayer dashboard for XFCE."""
import gi
import webbrowser

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, GLib, Pango

from settings import load_settings, save_settings
from prayer import (
    PRAYERS, get_state, get_day, get_week, prayer_datetime,
    format_time, format_duration, hijri_date, now_local
)


class PrayerWindow(Gtk.Window):
    def __init__(self):
        self.cfg = load_settings()

        super().__init__(title="مواقيت الصلاة")

        # استعادة آخر حجم محفوظ للنافذة
        saved_width = int(self.cfg.get("window_width", 510))
        saved_height = int(self.cfg.get("window_height", 770))

        self.set_default_size(saved_width, saved_height)
        self.set_size_request(360, 420)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_resizable(True)
        self.set_border_width(0)
        self.set_direction(Gtk.TextDirection.RTL)

        self.load_styles()

        self.root = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=14
        )
        self.root.set_margin_top(22)
        self.root.set_margin_bottom(16)
        self.root.set_margin_start(22)
        self.root.set_margin_end(22)

        self.add(self.root)

        self.initial_scroll_done = False

        self.build_header()
        self.build_hero()
        self.build_tabs()
        self.build_footer()

        self.connect("size-allocate", self.on_resize)
        self.connect("delete-event", self.on_window_close)

        self.update_view()

        GLib.timeout_add_seconds(1, self.update_view)

    # --------------------------------------------------
    # SAVE WINDOW SIZE
    # --------------------------------------------------

    def on_window_close(self, widget, event):
        width, height = self.get_size()

        self.cfg["window_width"] = width
        self.cfg["window_height"] = height

        self.save_cfg()

        return False

    # --------------------------------------------------
    # STYLES
    # --------------------------------------------------

    def load_styles(self):
        css = b"""
        window {
            background: #111916;
            color: #E8EFEA;
            font-family: 'Noto Sans Arabic', 'Noto Sans', sans-serif;
        }

        label { color: #E8EFEA; }

        #main-title {
            font-size: 21px;
            font-weight: 800;
            color: #F4F7F4;
        }

        #location { color: #9BAAA1; font-size: 11px; }
        #hijri { color: #A9B8AE; font-size: 11px; }

        #hero {
            background: #24372E;
            border: 1px solid #354B3F;
            border-radius: 20px;
            padding: 20px;
        }

        #hero-kicker { color: #B9C9BE; font-size: 12px; }
        #hero-name { color: #FFFFFF; font-size: 29px; font-weight: 800; }
        #hero-count { color: #F0C978; font-size: 34px; font-weight: 800; }
        #hero-time { color: #C4D0C8; font-size: 12px; }
        #hero-next { color: #D0DAD3; font-size: 11px; }

        #status-chip {
            background: #344B3E;
            color: #D9E8D9;
            border-radius: 10px;
            padding: 5px 10px;
            font-size: 10px;
        }

        #stats {
            background: #1B2721;
            border: 1px solid #2B3B32;
            border-radius: 14px;
            padding: 12px;
        }

        #stat-title { color: #91A297; font-size: 10px; }
        #stat-value { color: #E7EFE9; font-size: 14px; font-weight: 700; }
        #section-title { color: #EAF1EC; font-size: 15px; font-weight: 800; }
        #subtle { color: #8F9F95; font-size: 10px; }

        .prayer-row {
            background: #1B2721;
            border: 1px solid #293A30;
            border-radius: 13px;
            padding: 10px 12px;
        }

        .prayer-row.active-row {
            background: #304638;
            border: 1px solid #7C9A78;
        }

        .prayer-row.next-row {
            background: #2B352A;
            border: 1px solid #B99B5D;
        }

        .prayer-name {
            color: #E8F0EA;
            font-size: 13px;
            font-weight: 700;
        }

        .prayer-meta { color: #92A398; font-size: 10px; }
        .prayer-time { color: #E8EFEA; font-size: 13px; font-weight: 700; }
        .prayer-state { color: #B4C3B8; font-size: 10px; }

        .active-row .prayer-state { color: #D6E8C7; }
        .next-row .prayer-state { color: #F0D18F; }

        #footer { color: #77877D; font-size: 10px; }

        notebook {
            background: transparent;
        }

        notebook header {
            background: transparent;
            border: 0;
            padding: 0;
            margin: 0;
        }

        notebook header tab {
            background: #1B2721;
            color: #A8B6AC;
            border-radius: 9px 9px 0 0;
            padding: 9px 2px;
            margin: 0 2px;
            min-width: 0;
            border: 0;
        }

        notebook header tab:checked {
            background: #2D4035;
            color: #F2D18C;
        }

        notebook header tab label {
            color: inherit;
            font-size: 11px;
            font-weight: 700;
        }

        notebook stack {
            background: transparent;
        }

        button {
            background: #2A3B31;
            color: #E8EFEA;
            border: 1px solid #3A5043;
            border-radius: 9px;
            padding: 7px 12px;
        }

        button:hover { background: #354A3D; }

        entry {
            background: #1B2721;
            color: #E8EFEA;
            border: 1px solid #405448;
            border-radius: 8px;
            padding: 7px;
        }

        checkbutton { color: #DCE6DE; }

        progressbar { min-height: 7px; }

        progressbar trough {
            background: #42564A;
            border-radius: 7px;
            min-height: 7px;
        }

        progressbar progress {
            background: #E8C77C;
            border-radius: 7px;
            min-height: 7px;
        }

        scrolledwindow {
            border: 0;
            background: transparent;
        }

        window.compact #hero {
            padding: 12px;
            border-radius: 14px;
        }

        window.compact #hero-name {
            font-size: 23px;
        }

        window.compact #hero-count {
            font-size: 25px;
        }

        window.compact #main-title {
            font-size: 18px;
        }

        window.compact #stats {
            padding: 8px;
        }

        window.compact #stat-value {
            font-size: 12px;
        }

        window.compact .prayer-row {
            padding: 7px 9px;
        }

        window.compact notebook header tab {
            padding: 7px 1px;
            margin: 0 1px;
        }

        window.compact notebook header tab label {
            font-size: 10px;
        }

        window.compact button {
            padding: 5px 9px;
        }

        window.compact #hero-time,
        window.compact #hero-next {
            font-size: 10px;
        }
        """

        provider = Gtk.CssProvider()
        provider.load_from_data(css)

        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

    # --------------------------------------------------
    # RESPONSIVE WINDOW
    # --------------------------------------------------

    def on_resize(self, widget, allocation):
        width = allocation.width
        height = allocation.height

        compact = width < 470 or height < 620

        context = self.get_style_context()

        if compact:
            if not context.has_class("compact"):
                context.add_class("compact")

            self.root.set_spacing(8)
            self.root.set_margin_top(10)
            self.root.set_margin_bottom(10)
            self.root.set_margin_start(12)
            self.root.set_margin_end(12)

        else:
            if context.has_class("compact"):
                context.remove_class("compact")

            self.root.set_spacing(14)
            self.root.set_margin_top(22)
            self.root.set_margin_bottom(16)
            self.root.set_margin_start(22)
            self.root.set_margin_end(22)

        if hasattr(self, "stats_box"):
            if width < 410:
                self.stats_box.set_orientation(
                    Gtk.Orientation.VERTICAL
                )
                self.stats_box.set_spacing(6)
            else:
                self.stats_box.set_orientation(
                    Gtk.Orientation.HORIZONTAL
                )
                self.stats_box.set_spacing(9)

    # --------------------------------------------------
    # HELPERS
    # --------------------------------------------------

    def label(self, text="", name=None, xalign=1.0):
        w = Gtk.Label(label=text)
        w.set_xalign(xalign)
        w.set_line_wrap(True)
        w.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)

        if name:
            w.set_name(name)

        return w

    def make_scroller(self, child, horizontal=Gtk.PolicyType.NEVER):
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(
            horizontal,
            Gtk.PolicyType.AUTOMATIC
        )
        scroll.set_propagate_natural_width(False)
        scroll.set_propagate_natural_height(False)
        scroll.add(child)
        return scroll

    # --------------------------------------------------
    # HEADER
    # --------------------------------------------------

    def build_header(self):
        row = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL,
            spacing=8
        )

        title_box = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=3
        )

        title_box.pack_start(
            self.label("مواقيت الصلاة", "main-title"),
            False, False, 0
        )

        self.location_label = self.label("", "location")

        title_box.pack_start(
            self.location_label, False, False, 0
        )

        row.pack_start(title_box, True, True, 0)

        self.clock_label = self.label("", "location", 0.0)

        row.pack_end(
            self.clock_label, False, False, 0
        )

        self.root.pack_start(row, False, False, 0)

    # --------------------------------------------------
    # HERO AND STATISTICS
    # --------------------------------------------------

    def build_hero(self):
        self.hero = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=10
        )

        self.hero.set_name("hero")

        top = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL,
            spacing=8
        )

        self.hero_kicker = self.label(
            "الصلاة القادمة", "hero-kicker"
        )

        self.status_chip = self.label(
            "متبقي", "status-chip", 0.5
        )

        top.pack_start(self.hero_kicker, True, True, 0)
        top.pack_end(self.status_chip, False, False, 0)

        self.hero_name = self.label("الفجر", "hero-name")
        self.hero_count = self.label("00:00:00", "hero-count")
        self.hero_time = self.label("موعد الصلاة: --:--", "hero-time")

        self.progress = Gtk.ProgressBar()
        self.progress.set_show_text(False)

        self.hero_next = self.label("", "hero-next")

        for item in (
            top,
            self.hero_name,
            self.hero_count,
            self.hero_time,
            self.progress,
            self.hero_next
        ):
            self.hero.pack_start(item, False, False, 0)

        self.root.pack_start(self.hero, False, False, 0)

        self.stats_box = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL,
            spacing=9
        )

        self.prev_stat = self.make_stat(
            "من الصلاة السابقة", "—"
        )

        self.next_stat = self.make_stat(
            "للصلاة القادمة", "—"
        )

        self.stats_box.pack_start(
            self.prev_stat, True, True, 0
        )

        self.stats_box.pack_start(
            self.next_stat, True, True, 0
        )

        self.root.pack_start(
            self.stats_box, False, False, 0
        )

    def make_stat(self, title, value):
        box = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=5
        )

        box.set_name("stats")

        box.pack_start(
            self.label(title, "stat-title"),
            False, False, 0
        )

        value_label = self.label(value, "stat-value")
        value_label.set_ellipsize(Pango.EllipsizeMode.END)

        box.pack_start(value_label, False, False, 0)
        box.value_label = value_label

        return box

    # --------------------------------------------------
    # NOTEBOOK TABS
    # --------------------------------------------------

    def build_tabs(self):
        self.notebook = Gtk.Notebook()

        self.notebook.set_scrollable(False)
        self.notebook.set_halign(Gtk.Align.FILL)
        self.notebook.set_hexpand(True)

        # TODAY PAGE

        today_page = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=9
        )

        today_header = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL,
            spacing=8
        )

        today_header.pack_start(
            self.label("جدول الصلوات", "section-title"),
            True, True, 0
        )

        self.date_label = self.label("", "subtle", 0.0)

        today_header.pack_end(
            self.date_label, False, False, 0
        )

        today_page.pack_start(
            today_header, False, False, 0
        )

        self.prayer_container = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=7
        )

        self.prayer_widgets = {}

        for key, arabic_name in PRAYERS:
            row = Gtk.Box(
                orientation=Gtk.Orientation.HORIZONTAL,
                spacing=10
            )

            row.get_style_context().add_class("prayer-row")

            info = Gtk.Box(
                orientation=Gtk.Orientation.VERTICAL,
                spacing=3
            )

            name = self.label(arabic_name, "prayer-name")
            state = self.label("", "prayer-state")

            info.pack_start(name, False, False, 0)
            info.pack_start(state, False, False, 0)

            time_label = self.label(
                "--:--", "prayer-time", 0.0
            )

            row.pack_start(info, True, True, 0)
            row.pack_end(time_label, False, False, 0)

            self.prayer_container.pack_start(
                row, False, False, 0
            )

            self.prayer_widgets[key] = {
                "row": row,
                "name": name,
                "state": state,
                "time": time_label
            }

        today_page.pack_start(
            self.prayer_container, False, False, 0
        )

        self.today_page = today_page
        self.today_scroll = self.make_scroller(today_page)

        self.notebook.append_page(
            self.today_scroll,
            self.label("اليوم")
        )

        # WEEK PAGE

        week_page = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=6
        )

        self.week_container = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=7
        )

        self.week_container.set_margin_top(8)
        self.week_container.set_margin_bottom(8)

        week_scroll = self.make_scroller(
            self.week_container,
            Gtk.PolicyType.AUTOMATIC
        )

        week_page.pack_start(
            week_scroll, True, True, 0
        )

        self.notebook.append_page(
            week_page,
            self.label("الأسبوع")
        )

        # SETTINGS PAGE

        settings_page = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=12
        )

        settings_page.set_margin_top(14)
        settings_page.set_margin_bottom(10)

        self.notify_check = Gtk.CheckButton(
            label="إشعارات سطح المكتب (اختياري)"
        )

        self.notify_check.set_active(
            bool(self.cfg.get("notifications_enabled", False))
        )

        self.notify_check.connect(
            "toggled", self.on_notify_toggled
        )

        settings_page.pack_start(
            self.notify_check, False, False, 0
        )

        settings_page.pack_start(
            self.label(
                "النبض في الويدجيت: أصفر قبل 30 دقيقة، وأحمر قبل 10 دقائق.",
                "subtle"
            ),
            False, False, 0
        )

        location_button = Gtk.Button(
            label="تغيير المدينة والدولة"
        )

        location_button.connect(
            "clicked", self.change_location
        )

        settings_page.pack_start(
            location_button, False, False, 0
        )

        settings_scroll = self.make_scroller(settings_page)

        self.notebook.append_page(
            settings_scroll,
            self.label("الإعدادات")
        )

        # ABOUT PAGE

        about_page = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=10
        )

        about_page.set_margin_top(14)
        about_page.set_margin_bottom(10)

        about_card = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=6
        )

        about_card.get_style_context().add_class("prayer-row")

        about_card.pack_start(
            self.label(
                "تم الإنشاء بواسطة مسعود عبدالله",
                "prayer-name"
            ),
            False, False, 0
        )

        about_card.pack_start(
            self.label(
                "الموقع الشخصي: msaood.com",
                "prayer-meta"
            ),
            False, False, 0
        )

        about_card.pack_start(
            self.label(
                "البريد الإلكتروني: me@msaood.com",
                "prayer-meta"
            ),
            False, False, 0
        )

        about_card.pack_start(
            self.label(
                "مطور برمجيات وتطبيقات · م. مسعود عبدالله",
                "subtle"
            ),
            False, False, 0
        )

        about_page.pack_start(
            about_card, False, False, 0
        )

        website_btn = Gtk.Button(
            label="فتح الموقع msaood.com"
        )

        website_btn.connect(
            "clicked",
            lambda *_: webbrowser.open("https://msaood.com")
        )

        about_page.pack_start(
            website_btn, False, False, 0
        )

        about_scroll = self.make_scroller(about_page)

        self.notebook.append_page(
            about_scroll,
            self.label("حول")
        )

        self.root.pack_start(
            self.notebook, True, True, 0
        )

        self.notebook.show_all()

        # إعداد عناوين التبويبات
        for page_num in range(self.notebook.get_n_pages()):
            tab_label = self.notebook.get_tab_label(
                self.notebook.get_nth_page(page_num)
            )

            if isinstance(tab_label, Gtk.Label):
                tab_label.set_ellipsize(
                    Pango.EllipsizeMode.NONE
                )
                tab_label.set_line_wrap(False)
                tab_label.set_single_line_mode(True)
                tab_label.set_halign(Gtk.Align.CENTER)
                tab_label.set_hexpand(True)

            if tab_label:
                tab_label.set_size_request(0, -1)

    # --------------------------------------------------
    # AUTO SCROLL TO NEXT PRAYER
    # --------------------------------------------------

    def scroll_to_prayer(self, prayer_key):
        if prayer_key not in self.prayer_widgets:
            return False

        row = self.prayer_widgets[prayer_key]["row"]

        result = row.translate_coordinates(
            self.today_page, 0, 0
        )

        # إذا لم تكتمل عملية رسم الواجهة، أعد المحاولة
        if result is None or row.get_allocated_height() <= 1:
            return True

        _, y = result

        adjustment = self.today_scroll.get_vadjustment()

        page_size = adjustment.get_page_size()
        row_height = row.get_allocated_height()

        target = y - ((page_size - row_height) / 2)

        target = max(
            adjustment.get_lower(),
            min(
                target,
                adjustment.get_upper() - page_size
            )
        )

        adjustment.set_value(target)

        self.initial_scroll_done = True

        return False

    def schedule_initial_scroll(self, prayer_key):
        if self.initial_scroll_done:
            return False

        return self.scroll_to_prayer(prayer_key)

    # --------------------------------------------------
    # FOOTER
    # --------------------------------------------------

    def build_footer(self):
        row = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL,
            spacing=8
        )

        self.hijri_label = self.label("", "footer")

        close = Gtk.Button(label="إغلاق")
        close.connect("clicked", lambda *_: self.destroy())

        row.pack_start(
            self.hijri_label, True, True, 0
        )

        row.pack_end(
            close, False, False, 0
        )

        self.root.pack_start(
            row, False, False, 0
        )

    # --------------------------------------------------
    # SETTINGS
    # --------------------------------------------------

    def save_cfg(self):
        self.cfg = save_settings(self.cfg)

    def on_notify_toggled(self, widget):
        self.cfg["notifications_enabled"] = widget.get_active()
        self.save_cfg()

    def change_location(self, *_):
        dialog = Gtk.Dialog(
            title="تغيير الموقع",
            transient_for=self,
            flags=0
        )

        dialog.add_buttons(
            "إلغاء", Gtk.ResponseType.CANCEL,
            "حفظ", Gtk.ResponseType.OK
        )

        box = dialog.get_content_area()
        box.set_spacing(8)
        box.set_margin_top(12)
        box.set_margin_bottom(12)
        box.set_margin_start(12)
        box.set_margin_end(12)

        city = Gtk.Entry()
        city.set_text(self.cfg.get("city", "Riyadh"))

        country = Gtk.Entry()
        country.set_text(
            self.cfg.get("country", "Saudi Arabia")
        )

        box.pack_start(
            self.label("المدينة (بالإنجليزية):"),
            False, False, 0
        )

        box.pack_start(city, False, False, 0)

        box.pack_start(
            self.label("الدولة (بالإنجليزية):"),
            False, False, 0
        )

        box.pack_start(country, False, False, 0)

        dialog.show_all()

        if (
            dialog.run() == Gtk.ResponseType.OK
            and city.get_text().strip()
            and country.get_text().strip()
        ):
            self.cfg["city"] = city.get_text().strip()
            self.cfg["country"] = country.get_text().strip()

            self.save_cfg()
            self.update_view()

        dialog.destroy()

    # --------------------------------------------------
    # WEEK VIEW
    # --------------------------------------------------

    def refresh_week(self):
        for child in self.week_container.get_children():
            self.week_container.remove(child)

        try:
            today = now_local().date()

            for day, data in get_week():
                card = Gtk.Box(
                    orientation=Gtk.Orientation.VERTICAL,
                    spacing=6
                )

                card.get_style_context().add_class(
                    "prayer-row"
                )

                day_name = [
                    "الاثنين", "الثلاثاء", "الأربعاء",
                    "الخميس", "الجمعة", "السبت", "الأحد"
                ][day.weekday()]

                heading = self.label(
                    f'{day_name} · {day.strftime("%d/%m/%Y")}'
                    + (" · اليوم" if day == today else ""),
                    "prayer-name"
                )

                card.pack_start(
                    heading, False, False, 0
                )

                times = Gtk.Box(
                    orientation=Gtk.Orientation.HORIZONTAL,
                    spacing=4
                )

                for key, name in PRAYERS:
                    cell = Gtk.Box(
                        orientation=Gtk.Orientation.VERTICAL,
                        spacing=2
                    )

                    cell.set_size_request(65, -1)

                    cell.pack_start(
                        self.label(name, "subtle", 0.5),
                        False, False, 0
                    )

                    cell.pack_start(
                        self.label(
                            format_time(
                                prayer_datetime(data, key, day)
                            ),
                            "prayer-time",
                            0.5
                        ),
                        False, False, 0
                    )

                    times.pack_start(
                        cell, True, True, 0
                    )

                card.pack_start(
                    times, False, False, 0
                )

                self.week_container.pack_start(
                    card, False, False, 0
                )

        except Exception as exc:
            self.week_container.pack_start(
                self.label(f"تعذر تحميل الأسبوع: {exc}"),
                False, False, 0
            )

        self.week_container.show_all()

    # --------------------------------------------------
    # LIVE UPDATE
    # --------------------------------------------------

    def update_view(self):
        try:
            state = get_state()

            now = state["now"]

            prev_key, prev_name, prev_dt = state["previous"]
            next_key, next_name, next_dt = state["next"]

            elapsed = state["elapsed"]
            remaining = state["remaining"]
            active = state["active"]

            cfg = self.cfg

            self.location_label.set_text(
                f'{cfg["city"]} · {cfg["country"]}'
            )

            self.clock_label.set_text(
                now.strftime("%I:%M:%S %p")
                .replace("AM", "ص")
                .replace("PM", "م")
                .lstrip("0")
            )

            if active:
                self.hero_kicker.set_text("دخل وقت الصلاة")
                self.hero_name.set_text(prev_name)

                self.hero_count.set_text(
                    f"مضى {format_duration(elapsed)}"
                )

                self.hero_time.set_text(
                    f"وقت الصلاة: {format_time(prev_dt)}"
                )

                self.status_chip.set_text("وقت الصلاة")

                self.hero_next.set_text(
                    f"الصلاة التالية: {next_name} · "
                    f"{format_time(next_dt)}"
                )

            else:
                self.hero_kicker.set_text("الصلاة القادمة")
                self.hero_name.set_text(next_name)

                self.hero_count.set_text(
                    format_duration(remaining)
                )

                self.hero_time.set_text(
                    f"موعد الصلاة: {format_time(next_dt)}"
                )

                if remaining < 10 * 60:
                    self.status_chip.set_text(
                        "اقترب الأذان جداً"
                    )

                elif remaining < 30 * 60:
                    self.status_chip.set_text(
                        "اقترب الموعد"
                    )

                else:
                    self.status_chip.set_text(
                        "العد التنازلي"
                    )

                self.hero_next.set_text(
                    f"آخر صلاة: {prev_name} · "
                    f"مضى {format_duration(elapsed)}"
                )

            self.progress.set_fraction(
                state["progress"]
            )

            self.prev_stat.value_label.set_text(
                f"{format_duration(elapsed)} · {prev_name}"
            )

            self.next_stat.value_label.set_text(
                f"{format_duration(remaining)} · {next_name}"
            )

            self.date_label.set_text(
                now.strftime("%Y-%m-%d")
            )

            self.hijri_label.set_text(
                f'{hijri_date(state["today_data"])} · أم القرى'
            )

            today_events = {
                key: dt
                for key, _, dt in state["events"]
                if dt.date() == now.date()
            }

            for key, arabic_name in PRAYERS:
                w = self.prayer_widgets[key]

                dt = today_events.get(key)

                if dt is None:
                    data = get_day(now.date())
                    dt = prayer_datetime(
                        data, key, now.date()
                    )

                w["time"].set_text(format_time(dt))

                context = w["row"].get_style_context()

                context.remove_class("active-row")
                context.remove_class("next-row")

                if dt <= now:
                    passed = (now - dt).total_seconds()

                    w["state"].set_text(
                        f"مضى {format_duration(passed)}"
                    )

                    if (
                        key == prev_key
                        and active
                        and dt.date() == prev_dt.date()
                    ):
                        context.add_class("active-row")

                        w["state"].set_text(
                            f"حان وقتها · مضى "
                            f"{format_duration(elapsed)}"
                        )

                else:
                    left = (dt - now).total_seconds()

                    w["state"].set_text(
                        f"باقي {format_duration(left)}"
                    )

                    if (
                        key == next_key
                        and dt.date() == next_dt.date()
                    ):
                        context.add_class("next-row")

            # التمرير إلى الصلاة القادمة مرة واحدة عند التشغيل
            if not self.initial_scroll_done:
                GLib.timeout_add(
                    250,
                    self.schedule_initial_scroll,
                    next_key
                )

                # منع إنشاء مؤقت جديد في كل تحديث
                self.initial_scroll_done = True
                self.scroll_pending = True

            if self.notebook.get_current_page() == 1:
                self.refresh_week()

        except Exception as exc:
            self.hero_name.set_text(
                "تعذر تحديث المواقيت"
            )

            self.hero_time.set_text(str(exc))

        return True


if __name__ == "__main__":
    win = PrayerWindow()
    win.show_all()

    # بدء التمرير بعد ظهور النافذة واكتمال رسم عناصرها
    if not getattr(win, "initial_scroll_done", False):
        try:
            state = get_state()
            next_key = state["next"][0]

            win.initial_scroll_done = False

            GLib.timeout_add(
                250,
                win.schedule_initial_scroll,
                next_key
            )
        except Exception:
            pass

    Gtk.main()
