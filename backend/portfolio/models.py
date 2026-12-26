from math import ceil

from django.contrib.postgres.fields import ArrayField
from django.core import signing
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

from .images import check_size, prepare, upload_to

WORDS_A_MINUTE = 180
PREVIEW_SECONDS = 7 * 24 * 3600


class ImageSize(models.Model):
    """Knowing the picture size in advance keeps the page from jumping while it loads."""

    cover = models.ImageField(
        "rasm",
        upload_to=upload_to,
        validators=[check_size],
        blank=True,
        help_text="JPG, PNG yoki WebP, 10 MB gacha. O'zi kichraytiriladi.",
    )
    cover_width = models.PositiveIntegerField(null=True, editable=False)
    cover_height = models.PositiveIntegerField(null=True, editable=False)

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        if not self.cover:
            self.cover_width = self.cover_height = None
        elif size := prepare(self.cover):
            self.cover_width, self.cover_height = size
        super().save(*args, **kwargs)


class Profile(ImageSize):
    """The main text of the site. There is a single row."""

    name = models.CharField("ism", max_length=80)
    headline_uz = models.CharField("bosh sahifadagi katta gap", max_length=120, blank=True)
    headline_en = models.CharField("katta gap (inglizcha)", max_length=120, blank=True)
    title_uz = models.CharField("kasb", max_length=120)
    title_en = models.CharField("kasb (inglizcha)", max_length=120, blank=True)
    intro_uz = models.TextField("qisqa tanishtiruv", max_length=400)
    intro_en = models.TextField("qisqa tanishtiruv (inglizcha)", max_length=400, blank=True)
    about_uz = models.TextField("men haqimda", max_length=2000, blank=True)
    about_en = models.TextField("men haqimda (inglizcha)", max_length=2000, blank=True)

    class Meta:
        verbose_name = "bosh sahifa"
        verbose_name_plural = "bosh sahifa"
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


class Topic(models.Model):
    name_uz = models.CharField("nomi", max_length=40)
    name_en = models.CharField("nomi (inglizcha)", max_length=40, blank=True)
    slug = models.SlugField("manzildagi nomi", unique=True, help_text="Masalan: cloud")
    position = models.PositiveSmallIntegerField("tartib", default=0)

    class Meta:
        verbose_name = "yo'nalish"
        verbose_name_plural = "yo'nalishlar"
        ordering = ["position", "id"]

    def __str__(self):
        return self.name_uz


class Project(ImageSize):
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
    topics = models.ManyToManyField(Topic, verbose_name="yo'nalishlar", blank=True)
    status = models.CharField("holati", max_length=10, choices=Status, default=Status.OPEN)
    repo_url = models.URLField("kod manzili", blank=True)
    live_url = models.URLField("sayt manzili", blank=True)
    position = models.PositiveSmallIntegerField("tartib", default=0)
    published = models.BooleanField(
        "saytda ko'rinsin",
        default=False,
        help_text="Belgi olinsa, loyiha saytdan yashiriladi, lekin shu yerda qoladi.",
    )

    class Meta:
        verbose_name = "loyiha"
        verbose_name_plural = "loyihalar"
        ordering = ["position", "id"]

    def __str__(self):
        return self.name


class EntryQuerySet(models.QuerySet):
    def visible(self):
        return self.filter(published=True, published_at__lte=timezone.now())


class Entry(models.Model):
    """What an article and a quiz share: title, address, topics, a publishing time and a preview link."""

    # Keeps a preview link of one kind from opening another kind with the same id.
    PREVIEW = "preview"

    title_uz = models.CharField("sarlavha", max_length=140)
    title_en = models.CharField("sarlavha (inglizcha)", max_length=140, blank=True)
    slug = models.SlugField(
        "manzildagi nomi",
        max_length=150,
        unique=True,
        blank=True,
        help_text=(
            "Inglizcha va mavzusi haqida bo'lsin, masalan: first-docker-container. Bo'sh qoldirsangiz, inglizcha "
            "sarlavhadan yasaladi. Chiqqandan keyin o'zgartirmang, havolalar buziladi."
        ),
    )
    summary_uz = models.TextField("qisqacha", max_length=300, blank=True, help_text="Ro'yxatda sarlavha ostida turadi.")
    summary_en = models.TextField("qisqacha (inglizcha)", max_length=300, blank=True)
    topics = models.ManyToManyField(Topic, verbose_name="yo'nalishlar", blank=True)
    published = models.BooleanField(
        "saytda ko'rinsin",
        default=False,
        help_text="Belgi yo'q bo'lsa, bu qoralama: uni faqat siz ko'rasiz.",
    )
    published_at = models.DateTimeField(
        "chiqish vaqti", default=timezone.now, help_text="Kelajakdagi vaqt qo'ysangiz, o'sha paytda o'zi chiqadi."
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

    def __str__(self):
        return self.title_uz

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title_en or self.title_uz)[:140] or self.fallback_slug
            self.slug, number = base, 2
            while type(self).objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
                self.slug, number = f"{base}-{number}", number + 1
        super().save(*args, **kwargs)

    @property
    def fallback_slug(self):
        """The address when the title has no letters that fit one."""
        raise NotImplementedError

    @property
    def path(self):
        """Where it opens on the Uzbek side of the site."""
        raise NotImplementedError

    def preview_token(self):
        return signing.dumps(self.pk, salt=self.PREVIEW)

    def opens_with(self, token):
        try:
            return signing.loads(token, salt=self.PREVIEW, max_age=PREVIEW_SECONDS) == self.pk
        except signing.BadSignature:
            return False


class Post(Entry, ImageSize):
    class Kind(models.TextChoices):
        ARTICLE = "article", "Maqola"
        NEWS = "news", "Yangilik"
        DISCUSSION = "discussion", "Hamjamiyat mavzusi"

    SECTIONS = {"article": "articles", "news": "news", "discussion": "community"}
    WITH_COMMENTS = [Kind.ARTICLE, Kind.DISCUSSION]

    kind = models.CharField("turi", max_length=10, choices=Kind, default=Kind.ARTICLE)
    body_uz = models.TextField("matn", help_text="Markdown: ## sarlavha, **qalin**, [havola](https://...), ``` kod ```")
    body_en = models.TextField("matn (inglizcha)", blank=True)
    comments_open = models.BooleanField(
        "izoh yozish ochiq",
        default=True,
        # New articles can still be saved after a rollback to an older version.
        db_default=True,
        help_text="Belgi olinsa, yozilgan izohlar qoladi, yangisi qabul qilinmaydi. Yangiliklarga izoh yozilmaydi.",
    )

    objects = EntryQuerySet.as_manager()

    class Meta:
        verbose_name = "maqola yoki yangilik"
        verbose_name_plural = "maqola va yangiliklar"
        ordering = ["-published_at", "-id"]

    @property
    def fallback_slug(self):
        return self.kind

    @property
    def path(self):
        return f"/{self.SECTIONS[self.kind]}/{self.slug}"

    def minutes(self, lang):
        body = getattr(self, f"body_{lang}") or self.body_uz
        return max(1, ceil(len(body.split()) / WORDS_A_MINUTE))


class Discussion(Post):
    """A community topic. Only the owner opens one, members write under it."""

    class Meta:
        proxy = True
        verbose_name = "mavzu"
        verbose_name_plural = "hamjamiyat"

    def save(self, *args, **kwargs):
        self.kind = self.Kind.DISCUSSION
        super().save(*args, **kwargs)


class Image(ImageSize):
    """Pictures used inside articles."""

    title = models.CharField("rasmda nima bor", max_length=140, help_text="Rasmni ko'rmaydiganlar uchun o'qiladi.")
    created_at = models.DateTimeField("yuklangan", auto_now_add=True)

    class Meta:
        verbose_name = "rasm"
        verbose_name_plural = "rasmlar"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    @property
    def markdown(self):
        return f"![{self.title}]({reverse('media', args=[self.cover.name])})" if self.cover else ""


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
