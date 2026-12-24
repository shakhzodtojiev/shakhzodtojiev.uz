"""Boshlang'ich loyihalar yashiriladi: qaysi biri ko'rinishini egasi admin panelda tanlaydi."""

from django.db import migrations

NAMES = [
    "huawei-neteco-api",
    "Yordamchim",
    "tas-ix",
    "AWS Community Day",
    "telegram-custom-emoji-generator",
]


def hide(apps, schema_editor):
    apps.get_model("portfolio", "Project").objects.filter(name__in=NAMES).update(published=False)


class Migration(migrations.Migration):
    dependencies = [("portfolio", "0002_first_content")]
    operations = [migrations.RunPython(hide, migrations.RunPython.noop)]
