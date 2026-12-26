import re

from django.core.exceptions import ValidationError
from django.db import models

ISSUE = re.compile(r"https://github\.com/([\w.-]+/[\w.-]+)/issues/(\d+)")


class TaskQuerySet(models.QuerySet):
    def visible(self):
        return self.filter(state=Task.State.SHOWN, open=True).exclude(title_uz="")

    def on_github(self):
        return self.filter(url__regex=f"^{ISSUE.pattern}$").exclude(state=Task.State.SKIPPED)


class Task(models.Model):
    """One open task in someone's open source project that an Uzbek speaker can do.

    GitHub is searched for new ones by itself, but nothing found there shows on the site
    until the owner words it and marks it as shown.
    """

    class State(models.TextChoices):
        FOUND = "found", "Topildi, ko'rib chiqing"
        SHOWN = "shown", "Saytda"
        SKIPPED = "skipped", "Kerak emas"

    class Kind(models.TextChoices):
        TRANSLATION = "translation", "Tarjima"
        TEXT = "text", "Matn va hujjat"
        CODE = "code", "Kod"
        TEST = "test", "Sinab ko'rish"

    state = models.CharField("holati", max_length=10, choices=State, default=State.SHOWN)
    kind = models.CharField("turi", max_length=12, choices=Kind, default=Kind.TRANSLATION)
    project = models.CharField("loyiha", max_length=80, help_text="Masalan: Godot")
    title_uz = models.CharField("nima qilish kerak", max_length=140, blank=True, help_text="Bo'sh bo'lsa, saytda chiqmaydi.")
    title_en = models.CharField("nima qilish kerak (inglizcha)", max_length=140, blank=True)
    text_uz = models.TextField("izoh", max_length=500, blank=True, help_text="Loyiha nima va ish nimadan iborat, 1-3 gap.")
    text_en = models.TextField("izoh (inglizcha)", max_length=500, blank=True)
    url = models.URLField("manzil", unique=True, help_text="Topshiriq turgan sahifa, masalan GitHub'dagi issue.")
    easy = models.BooleanField(
        "brauzerning o'zida", default=False, help_text="Kompyuterga hech narsa o'rnatmasdan bajarsa bo'ladi."
    )
    position = models.PositiveSmallIntegerField("tartib", default=100, help_text="Kichik raqam oldin chiqadi.")
    # What GitHub says. Tasks elsewhere stay open until the owner takes them off.
    found_title = models.CharField("GitHub'dagi nomi", max_length=300, blank=True, editable=False)
    open = models.BooleanField("ochiq", default=True, editable=False)
    checked_at = models.DateTimeField("tekshirilgan", null=True, editable=False)
    created_at = models.DateTimeField("qo'shilgan", auto_now_add=True)

    objects = TaskQuerySet.as_manager()

    class Meta:
        verbose_name = "topshiriq"
        verbose_name_plural = "topshiriqlar"
        ordering = ["position", "-id"]

    def __str__(self):
        return self.title_uz or self.found_title or self.url

    def clean(self):
        if self.state == self.State.SHOWN and not self.title_uz:
            raise ValidationError({"title_uz": "Saytga chiqarish uchun nima qilish kerakligini yozing."})
        if self.text_uz and self.title_en and not self.text_en:
            raise ValidationError({"text_en": "Izohning inglizchasini ham yozing."})

    @property
    def issue(self):
        """("owner/name", number) of a GitHub issue, or None."""
        found = ISSUE.fullmatch(self.url)
        return (found[1], int(found[2])) if found else None
