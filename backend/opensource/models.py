from django.core.exceptions import ValidationError
from django.db import models

from accounts import names
from portfolio.models import Entry, EntryQuerySet, ImageSize
from quizzes.models import Quiz


class Program(Entry, ImageSize):
    """An open source program: what it is, how to install it, a quiz about it and a video lesson."""

    PREVIEW = "preview-program"

    replaces = models.CharField(
        "nimaning o'rniga", max_length=140, blank=True, help_text="Pullik yoki yopiq dasturlar, masalan: Google Drive, Dropbox"
    )
    license = models.CharField("litsenziya", max_length=60, blank=True, help_text="Masalan: AGPL-3.0")
    site_url = models.URLField("rasmiy sayti", blank=True)
    repo_url = models.URLField("kodi", blank=True, help_text="Masalan: https://github.com/nextcloud/server")
    body_uz = models.TextField("tanishuv", help_text="Bu nima, kimga kerak. Markdown ishlaydi.")
    body_en = models.TextField("tanishuv (inglizcha)", blank=True)
    install_uz = models.TextField(
        "o'rnatish",
        blank=True,
        help_text="O'zingiz ishlatib ko'rgan qadamlar. Markdown: ### qadam nomi, ``` buyruq ```",
    )
    install_en = models.TextField("o'rnatish (inglizcha)", blank=True)
    tested_version = models.CharField(
        "sinalgan versiya", max_length=40, blank=True, help_text="Qadamlar qaysi versiyada ishlatib ko'rilgan."
    )
    tested_at = models.DateField("sinalgan kun", null=True, blank=True)
    quiz = models.OneToOneField(
        Quiz, models.SET_NULL, null=True, blank=True, related_name="program", verbose_name="sinov testi"
    )
    video_url = models.URLField("video dars", blank=True, help_text="YouTube havolasi. Keyin ham qo'shsa bo'ladi.")
    author_name = models.CharField(
        "sahifani yozgan", max_length=60, blank=True, default="", db_default="", help_text="Bo'sh bo'lsa, sahifa sizniki."
    )
    author_github = models.CharField("yozganning GitHub nomi", max_length=64, blank=True, default="", db_default="")

    objects = EntryQuerySet.as_manager()

    class Meta:
        verbose_name = "dastur"
        verbose_name_plural = "dasturlar"
        ordering = ["-published_at", "-id"]

    @property
    def fallback_slug(self):
        return "program"

    @property
    def path(self):
        return f"/open-source/{self.slug}"

    def clean(self):
        super().clean()
        self.author_github = names.github(self.author_github)
        if self.author_github and not self.author_name:
            raise ValidationError({"author_name": "Yozgan odamning ismini ham yozing."})
        if self.body_en and self.install_uz and not self.install_en:
            raise ValidationError({"install_en": "O'rnatish qadamlarining inglizchasini ham yozing."})
        if bool(self.tested_version) != bool(self.tested_at):
            raise ValidationError({"tested_at": "Sinalgan versiya va kunni birga yozing."})
