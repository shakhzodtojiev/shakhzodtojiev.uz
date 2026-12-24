from django.contrib.postgres.fields import ArrayField
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Profile(models.Model):
    """Sahifaning asosiy matni. Bitta yozuv bo'ladi."""

    name = models.CharField("ism", max_length=80)
    title_uz = models.CharField("kasb", max_length=120)
    title_en = models.CharField("kasb (inglizcha)", max_length=120, blank=True)
    intro_uz = models.TextField("qisqa tanishtiruv", max_length=400)
    intro_en = models.TextField("qisqa tanishtiruv (inglizcha)", max_length=400, blank=True)
    about_uz = models.TextField("men haqimda", max_length=2000, blank=True)
    about_en = models.TextField("men haqimda (inglizcha)", max_length=2000, blank=True)

    class Meta:
        verbose_name = "profil"
        verbose_name_plural = "profil"
        constraints = [
            models.CheckConstraint(condition=models.Q(pk=1), name="profile_single_row"),
        ]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)


class Link(models.Model):
    label = models.CharField("nomi", max_length=40)
    url = models.URLField("manzil")
    position = models.PositiveSmallIntegerField("tartib", default=0)

    class Meta:
        verbose_name = "havola"
        verbose_name_plural = "havolalar"
        ordering = ["position", "id"]

    def __str__(self):
        return self.label


class Project(models.Model):
    class Status(models.TextChoices):
        LIVE = "live", "Ishlab turibdi"
        OPEN = "open", "Ochiq kod"
        BUILDING = "building", "Ishlanmoqda"

    name = models.CharField("nomi", max_length=80)
    summary_uz = models.CharField("bir qatorda", max_length=120)
    summary_en = models.CharField("bir qatorda (inglizcha)", max_length=120, blank=True)
    description_uz = models.TextField("tavsif", max_length=1200)
    description_en = models.TextField("tavsif (inglizcha)", max_length=1200, blank=True)
    stack = ArrayField(
        models.CharField(max_length=30),
        verbose_name="texnologiyalar",
        default=list,
        blank=True,
        help_text="Vergul bilan ajrating: Python, Django",
    )
    status = models.CharField("holati", max_length=10, choices=Status, default=Status.OPEN)
    units = models.PositiveSmallIntegerField(
        "balandligi",
        default=2,
        validators=[MinValueValidator(1), MaxValueValidator(3)],
        help_text="Shkafda nechta joy egallaydi, 1 dan 3 gacha. Kattasi ko'proq ko'zga tashlanadi.",
    )
    repo_url = models.URLField("kod manzili", blank=True)
    live_url = models.URLField("sayt manzili", blank=True)
    position = models.PositiveSmallIntegerField("tartib", default=0)
    published = models.BooleanField("saytda ko'rinsin", default=True)

    class Meta:
        verbose_name = "loyiha"
        verbose_name_plural = "loyihalar"
        ordering = ["position", "id"]

    def __str__(self):
        return self.name


class Message(models.Model):
    name = models.CharField("ism", max_length=80)
    contact = models.CharField("Telegram yoki email", max_length=120)
    text = models.TextField("xabar", max_length=3000)
    created_at = models.DateTimeField("kelgan vaqti", auto_now_add=True)
    is_read = models.BooleanField("o'qilgan", default=False)

    class Meta:
        verbose_name = "xabar"
        verbose_name_plural = "xabarlar"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name}: {self.text[:40]}"
