"""Yangi bosh sahifa matni, yo'nalishlar va bitta namuna qoralama. Egasi o'zgartirgan matnga tegmaydi."""

from django.db import migrations

HEADLINE = {
    "headline_uz": "Kod yozaman, bulut quraman va bilganimni bo‘lishaman",
    "headline_en": "I write code, build clouds and share what I learn",
}

OLD_ABOUT_START = "Ishim ko‘proq serverda o‘tadi"
ABOUT = {
    "about_uz": (
        "Python, TypeScript va boshqa tillarda kod yozaman. Backend, frontend, veb-saytlar va AI "
        "sohasida ishlaganman, bulut muhandisi bo‘lganman va monitoring bo‘limlarida ishlaganman. "
        "Shu tajribamdan maqolalar yozaman va loyihalarimni shu yerda bo‘lishaman."
    ),
    "about_en": (
        "I write code in Python, TypeScript and other languages. I have worked on backends, "
        "frontends, websites and AI, and in cloud engineering and monitoring teams. Here I write "
        "about that experience and share my projects."
    ),
}

TOPICS = [
    ("backend", "Backend", "Backend"),
    ("frontend", "Frontend", "Frontend"),
    ("ai", "AI", "AI"),
    ("cloud", "Cloud", "Cloud"),
    ("monitoring", "Monitoring", "Monitoring"),
]

SAMPLE = """Bu namuna qoralama. Uni faqat siz ko‘rasiz, matnini o‘chirib, o‘zingiznikini yozing.

## Kichik sarlavha

Oddiy matn shunday yoziladi. Muhim so‘zni **qalin** qiling, manzilni [havola](https://shakhzodtojiev.uz) qilib qo‘ying.

- ro‘yxatning birinchi bandi
- ikkinchi bandi

> Birovning gapini shunday keltirasiz.

Kod alohida blokda turadi:

```python
def salom(ism: str) -> str:
    return f"Salom, {ism}!"
```

| Buyruq | Nima qiladi |
| --- | --- |
| `docker ps` | ishlab turgan konteynerlar |
| `docker logs` | konteyner yozuvlari |

Rasm qo‘yish uchun uni admin paneldagi “Rasmlar” bo‘limiga yuklang va u bergan yozuvni shu yerga qo‘ying.
"""


def load(apps, schema_editor):
    Profile = apps.get_model("portfolio", "Profile")
    Topic = apps.get_model("portfolio", "Topic")
    Post = apps.get_model("portfolio", "Post")

    Profile.objects.filter(headline_uz="").update(**HEADLINE)
    Profile.objects.filter(about_uz__startswith=OLD_ABOUT_START).update(**ABOUT)
    for position, (slug, uz, en) in enumerate(TOPICS, start=1):
        Topic.objects.get_or_create(slug=slug, defaults={"name_uz": uz, "name_en": en, "position": position})
    Post.objects.create(
        title_uz="Namuna: maqola qanday yoziladi",
        slug="namuna",
        summary_uz="Sarlavha, ro‘yxat, kod, jadval va rasm qanday qo‘yilishi.",
        body_uz=SAMPLE,
        published=False,
    )


class Migration(migrations.Migration):
    dependencies = [("portfolio", "0004_articles_and_topics")]
    operations = [migrations.RunPython(load, migrations.RunPython.noop)]
