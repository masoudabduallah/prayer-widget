# مواقيت الصلاة – XFCE Genmon & Conky

مشروع لمتابعة مواقيت الصلاة على سطح مكتب Linux باستخدام XFCE، مع عرض مواقيت الصلاة بطريقتين:

- **Conky:** لعرض مواقيت الصلاة على سطح المكتب.
- **XFCE Genmon:** لعرض مواقيت الصلاة داخل شريط XFCE Panel.

يوفر المشروع واجهة GTK3 إضافية لعرض الصلاة القادمة والوقت المتبقي، بالإضافة إلى نافذة منبثقة تعرض تفاصيل المواقيت والإعدادات.

## السلوك الأساسي

- قبل الصلاة بأكثر من 30 دقيقة: تعرض الويدجت الصلاة القادمة والوقت المتبقي بشكل عادي.
- عند بقاء أقل من 30 دقيقة: يبدأ لون الويدجت بالنبض الأصفر البطيء.
- عند بقاء أقل من 10 دقائق: يتحول إلى نبض أحمر أسرع حتى دخول وقت الصلاة.
- من دخول وقت الصلاة ولمدة 20 دقيقة: تعرض الصلاة الحالية والوقت المنقضي منذ دخول وقتها.
- بعد 20 دقيقة: تعود تلقائياً لعرض الصلاة التالية والعد التنازلي لها.
- النافذة المنبثقة تعرض ملخص الصلاة السابقة والقادمة، وشريط تقدم بينهما، وجدول اليوم الذي يعرض لكل فرض الوقت وكم مضى أو كم بقي، إضافة إلى جدول أسبوعي وإعدادات المدينة.
- واجهة سطح المكتب تعرض الصلاة القادمة وقائمة الصلوات اليومية.
- الإشعارات والصوت متوقفان افتراضياً، ويمكن تفعيل إشعارات سطح المكتب اختيارياً.

## المتطلبات

يفترض أن المستخدم لديه بيئة XFCE مثبتة مسبقاً.

### البرامج المطلوبة

- **Conky:** لعرض مواقيت الصلاة على سطح المكتب.
- **XFCE Generic Monitor (Genmon):** لعرض مواقيت الصلاة داخل شريط النظام.

### المكتبات

- Python 3
- GTK 3
- PyGObject
- Pycairo
- اتصال بالإنترنت لجلب المواقيت من AlAdhan API.

## تثبيت المتطلبات

اختر التوزيعة التي تستخدمها. الأوامر التالية تثبت Conky وGenmon ومكتبات تشغيل المشروع، ولا تقوم بتثبيت XFCE.

### Ubuntu / Debian

```bash
sudo apt update
sudo apt install conky-all xfce4-genmon-plugin \
python3 python3-gi gir1.2-gtk-3.0 python3-cairo
```

### Fedora

```bash
sudo dnf install conky xfce4-genmon-plugin \
python3 python3-gobject gtk3 python3-cairo
```

### Arch Linux

```bash
sudo pacman -S conky xfce4-genmon-plugin \
python python-gobject gtk3 python-cairo
```

## التثبيت

انسخ محتويات المشروع إلى:

```bash
/config/prayer-widget/
```

تأكد من وجود الملفات الأساسية داخل المجلد:

- `prayer.py`
- `popup.py`
- `settings.py`
- `settings.json`
- `desktop_widget.py`

ثم اختبر:

```bash
python3 /config/prayer-widget/prayer.py
python3 /config/prayer-widget/popup.py
```

## إعداد Conky

بعد تثبيت Conky، تأكد من وجود ملف إعدادات Conky الخاص بالمشروع في المسار المحدد ضمن ملفات المشروع.

شغّل Conky باستخدام ملف الإعدادات الخاص بالمشروع:

```bash
conky -c /config/prayer-widget/conky.conf
```

إذا كان اسم ملف الإعدادات أو مساره مختلفاً، استخدم المسار الصحيح الموجود في المشروع.

## إعداد Genmon في شريط XFCE

1. افتح إعدادات لوحة XFCE (Panel).
2. اختر **Add New Items**.
3. ابحث عن **Generic Monitor (Genmon)** وأضفه.
4. افتح إعدادات الإضافة واضبط القيم التالية:

**Command:**

```bash
python3 /config/prayer-widget/prayer.py
```

**Update interval:** ثانية واحدة (1 second).

**Command timeout:** 15 ثانية أو أكثر.

اضغط على نص الويدجيت لفتح النافذة المنبثقة.

## الإعدادات

يمكن تغيير المدينة والدولة من تبويب الإعدادات في النافذة.

تُحفظ الإعدادات في `settings.json`.

الإعدادات الافتراضية:

- المنطقة الزمنية: `Asia/Riyadh`
- طريقة الحساب: أم القرى (Method 4).

## المواقع الرسمية والتوثيق

- XFCE: https://www.xfce.org/
- Conky: https://conky.cc/
- Conky Documentation: https://conky.cc/documents/quick-start
- XFCE Genmon Documentation: https://docs.xfce.org/panel-plugins/xfce4-genmon-plugin/start
- AlAdhan: https://aladhan.com/

## ملاحظات

- مدة الكاش 12 ساعة، وملفات الكاش تتمايز بحسب المدينة والدولة وطريقة الحساب.
- يعتمد المشروع على AlAdhan API لجلب مواقيت الصلاة.
- يلزم تشغيل المشروع ضمن جلسة XFCE رسومية تتوفر فيها GTK3 وPango والخطوط المناسبة لعرض العربية.
