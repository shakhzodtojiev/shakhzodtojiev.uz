from django.db import migrations

# next.config.ts redirects the old addresses.
RENAMED = {
    ("portfolio", "Post"): {
        "saytimning-kodi-endi-hammaga-ochiq": "this-site-is-open-source",
        "docker-1-dars-birinchi-konteyner": "first-docker-container",
    },
    ("quizzes", "Quiz"): {
        "docker-1-dars-testi": "first-docker-container",
        "docker-asoslari": "docker-basics",
    },
    ("courses", "Course"): {"docker-noldan": "docker-from-zero"},
}


def rename(apps, back=False):
    for model, slugs in RENAMED.items():
        for old, new in slugs.items():
            old, new = (new, old) if back else (old, new)
            apps.get_model(*model).objects.filter(slug=old).update(slug=new)


class Migration(migrations.Migration):
    dependencies = [
        ("courses", "0002_english_addresses_help"),
        ("portfolio", "0009_english_addresses_help"),
        ("quizzes", "0002_english_addresses_help"),
    ]

    operations = [
        migrations.RunPython(lambda apps, editor: rename(apps), lambda apps, editor: rename(apps, back=True)),
    ]
