"""Saytning boshlang'ich mazmuni. Keyin hammasi admin paneldan o'zgartiriladi."""

from django.db import migrations

PROFILE = {
    "name": "Shakhzod Tojiev",
    "title_uz": "AI/ML muhandisi va bulut arxitektori",
    "title_en": "AI/ML engineer and cloud architect",
    "intro_uz": (
        "Toshkentda yashaydigan dasturchiman. Python, Go va TypeScript’da kengayadigan "
        "tizimlar yozaman, bulut infratuzilmasi bilan ishlayman."
    ),
    "intro_en": (
        "I’m a software developer in Tashkent. I write systems that scale in Python, Go "
        "and TypeScript, and I work with cloud infrastructure."
    ),
    "about_uz": (
        "Ishim ko‘proq serverda o‘tadi: backend, ma’lumotlar bazasi, API va ularni ishlatib "
        "turadigan infratuzilma. Data markaz uskunalari uchun yozgan vositalarim ochiq kodda "
        "turadi, ularni o‘z ishingizda bemalol ishlating."
    ),
    "about_en": (
        "Most of my work happens on the server: backends, databases, APIs and the "
        "infrastructure that keeps them running. The tools I wrote for data center equipment "
        "are open source, so feel free to use them in your own work."
    ),
}

LINKS = [
    ("GitHub", "https://github.com/shakhzodtojiev"),
    ("LinkedIn", "https://www.linkedin.com/in/shakhzodtojiev/"),
    ("Telegram", "https://t.me/shaxzodtojiyev"),
    ("GitLab", "https://gitlab.com/shakhzodtojiev"),
]

PROJECTS = [
    {
        "name": "huawei-neteco-api",
        "summary_uz": "Huawei NetEco uchun Python kutubxonasi",
        "summary_en": "A Python library for Huawei NetEco",
        "description_uz": (
            "NetEco data markazdagi elektr, sovitish va server shkaflarini kuzatadi. Bu kutubxona "
            "o‘sha ma’lumotlarni Python’dan o‘qiydi: quvvat sarfi, PUE, qurilmalar holati, "
            "ogohlantirishlar va shkaflar ro‘yxati."
        ),
        "description_en": (
            "NetEco watches power, cooling and server cabinets in a data center. This library reads "
            "that data from Python: power use, PUE, device status, alarms and the list of cabinets."
        ),
        "stack": ["Python"],
        "status": "open",
        "units": 3,
        "repo_url": "https://github.com/shakhzodtojiev/huawei-neteco-api",
    },
    {
        "name": "Yordamchim",
        "summary_uz": "Maktab o‘qituvchilari uchun platforma",
        "summary_en": "A platform for school teachers",
        "description_uz": (
            "O‘qituvchilar attestatsiyaga test yechib tayyorlanadi va taqdimotlardan foydalanadi. "
            "Telegram ichidan ham kirsa bo‘ladi."
        ),
        "description_en": (
            "Teachers practise for their certification with tests and use ready presentations. "
            "They can also sign in from inside Telegram."
        ),
        "stack": ["Next.js", "Django", "PostgreSQL"],
        "status": "open",
        "units": 2,
        "repo_url": "https://github.com/shakhzodtojiev/yordamchim.uz",
    },
    {
        "name": "tas-ix",
        "summary_uz": "TAS-IX tarmoqlarini firewall va DPI’ga yuklash",
        "summary_en": "TAS-IX networks, ready for a firewall or DPI",
        "description_uz": (
            "TAS-IX e’lon qilgan manzillar ro‘yxatini olib, bulut firewall’i uchun CSV, Huawei DPI "
            "uchun Excel fayl tayyorlaydi. Shunda mahalliy trafik xalqaro kanalga chiqmaydi."
        ),
        "description_en": (
            "Takes the address list TAS-IX publishes and makes a CSV for a cloud firewall and an "
            "Excel file for Huawei DPI, so local traffic stays off the international link."
        ),
        "stack": ["Python", "Bash"],
        "status": "open",
        "units": 2,
        "repo_url": "https://github.com/shakhzodtojiev/tas-ix",
    },
    {
        "name": "AWS Community Day",
        "summary_uz": "Markaziy Osiyo konferensiyasining sayti",
        "summary_en": "The site of a Central Asian conference",
        "description_uz": (
            "2026-yil 25-sentabrdagi Toshkent konferensiyasi uchun sayt: dastur, ma’ruzachilar "
            "va ro‘yxatdan o‘tish."
        ),
        "description_en": (
            "The site for the Tashkent conference of September 25, 2026: programme, speakers "
            "and registration."
        ),
        "stack": ["React", "Vite"],
        "status": "live",
        "units": 2,
        "repo_url": "https://github.com/shakhzodtojiev/awsug.uz",
        "live_url": "https://shakhzodtojiev.github.io/awsug.uz/",
    },
    {
        "name": "telegram-custom-emoji-generator",
        "summary_uz": "Telegram uchun harakatli emoji yasaydi",
        "summary_en": "Makes animated emoji for Telegram",
        "description_uz": (
            "Keng video yoki bannerni teng kvadratlarga bo‘ladi va Telegram talabiga mos "
            "harakatli emoji to‘plamini chiqaradi."
        ),
        "description_en": (
            "Cuts a wide video or banner into equal squares and turns them into an animated emoji "
            "pack that meets Telegram’s rules."
        ),
        "stack": ["Python", "FFmpeg"],
        "status": "open",
        "units": 1,
        "repo_url": "https://github.com/shakhzodtojiev/telegram-custom-emoji-generator",
    },
    {
        # Repoda hozircha faqat README bor, shuning uchun yashirin turadi.
        "name": "Cloud Nexus",
        "summary_uz": "Bulut arxitekturasi loyihasi",
        "summary_en": "A cloud architecture project",
        "description_uz": "Bulut arxitekturasi va infratuzilmasi bo‘yicha loyiha va hujjatlar.",
        "description_en": "A project and documentation on cloud architecture and infrastructure.",
        "status": "building",
        "units": 1,
        "repo_url": "https://github.com/shakhzodtojiev/cloudnexus.uz",
        "published": False,
    },
]


def load(apps, schema_editor):
    Profile = apps.get_model("portfolio", "Profile")
    Link = apps.get_model("portfolio", "Link")
    Project = apps.get_model("portfolio", "Project")
    Profile.objects.create(pk=1, **PROFILE)
    for position, (label, url) in enumerate(LINKS, start=1):
        Link.objects.create(label=label, url=url, position=position)
    for position, project in enumerate(PROJECTS, start=1):
        Project.objects.create(position=position, **project)


class Migration(migrations.Migration):
    dependencies = [("portfolio", "0001_initial")]
    operations = [migrations.RunPython(load, migrations.RunPython.noop)]
