import hashlib
import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.models import User
from django.core.validators import URLValidator
from django.db import models
from django.utils import timezone
from django.utils.crypto import constant_time_compare, salted_hmac

from portfolio.images import upload_to
from portfolio.models import Profile

from . import names
from .avatars import square

SEEN_EVERY = timedelta(minutes=10)
FRESH = timedelta(minutes=15)
CODE_AGE = timedelta(minutes=10)
CODE_TRIES = 5


class Member(models.Model):
    """Every user's profile. Login, email and password stay in Django's own user model."""

    user = models.OneToOneField(User, models.CASCADE, verbose_name="hisob")
    name = models.CharField("ism", max_length=60)
    avatar = models.ImageField("rasm", upload_to=upload_to, blank=True, help_text="JPG, PNG yoki WebP, 5 MB gacha.")
    work = models.CharField("kasb", max_length=80, blank=True)
    city = models.CharField("shahar", max_length=60, blank=True)
    about = models.TextField("o'zi haqida", max_length=500, blank=True)
    website = models.URLField("sayt", blank=True, validators=[URLValidator(["http", "https"])])
    telegram = models.CharField("Telegram", max_length=64, blank=True, help_text="Faqat nomi, masalan: ali_valiyev")
    github = models.CharField("GitHub", max_length=64, blank=True)
    public = models.BooleanField(
        "profil hammaga ko'rinsin",
        default=True,
        help_text="Profil manzilida login ko'rinadi. Admin hisobida bu belgini qo'ymagan ma'qul.",
    )
    ranked = models.BooleanField(
        "test natijalari ko'rinsin",
        default=False,
        db_default=False,
        help_text="Natijalari reytingda va profilida hammaga chiqadi. Buni foydalanuvchining o'zi yoqadi.",
    )
    seen_at = models.DateTimeField("oxirgi marta kirgan", null=True, editable=False)

    class Meta:
        verbose_name = "foydalanuvchi profili"
        verbose_name_plural = "foydalanuvchi profillari"

    def __str__(self):
        return self.name

    @property
    def shown_name(self):
        """The name shown on comments. If a hidden profile has its login in place of a name, it isn't revealed."""
        if self.public or self.name.lower() != self.user.username.lower():
            return self.name
        site = Profile.objects.first() if self.user.is_superuser else None
        return site.name if site else None

    def clean(self):
        self.telegram = names.telegram(self.telegram)
        self.github = names.github(self.github)
        if self.avatar and not self.avatar._committed:
            self._square = square(self.avatar.file)

    def save(self, *args, **kwargs):
        # A picture uploaded in the admin panel was already checked and cropped in clean().
        if ready := self.__dict__.pop("_square", None):
            self.avatar.save("avatar.webp", ready, save=False)
        super().save(*args, **kwargs)


class Session(models.Model):
    """One signed-in device. Only the hash of its key is stored, never the key."""

    user = models.ForeignKey(User, models.CASCADE, related_name="site_sessions", verbose_name="hisob")
    key_hash = models.CharField(max_length=64, unique=True, editable=False)
    # This is what ends older sessions by itself when the password changes.
    password_mark = models.CharField(max_length=128, editable=False)
    device = models.CharField("qurilma", max_length=60, blank=True)
    created_at = models.DateTimeField("kirgan", auto_now_add=True)
    seen_at = models.DateTimeField("oxirgi faollik", default=timezone.now)

    class Meta:
        verbose_name = "kirilgan qurilma"
        verbose_name_plural = "kirilgan qurilmalar"
        ordering = ["-seen_at"]

    def __str__(self):
        return self.device or "Noma'lum qurilma"

    @staticmethod
    def hash(key):
        return hashlib.sha256(key.encode()).hexdigest()

    @classmethod
    def alive(cls):
        return cls.objects.filter(seen_at__gt=timezone.now() - settings.SITE_SESSION_AGE)

    @classmethod
    def start(cls, user, device):
        """Returns a new key. It is visible only here and can't be read again later."""
        cls.objects.filter(seen_at__lte=timezone.now() - settings.SITE_SESSION_AGE).delete()
        key = secrets.token_urlsafe(32)
        mark = user.get_session_auth_hash()
        cls.objects.create(user=user, key_hash=cls.hash(key), password_mark=mark, device=device)
        Member.objects.filter(user=user).update(seen_at=timezone.now())
        return key

    @classmethod
    def find(cls, key):
        session = cls.alive().select_related("user__member").filter(key_hash=cls.hash(key)).first()
        if not session or not session.user.is_active:
            return None
        if not constant_time_compare(session.password_mark, session.user.get_session_auth_hash()):
            session.delete()
            return None
        if session.seen_at < timezone.now() - SEEN_EVERY:
            now = timezone.now()
            cls.objects.filter(pk=session.pk).update(seen_at=now)
            Member.objects.filter(user=session.user).update(seen_at=now)
        return session

    @property
    def fresh(self):
        return self.created_at > timezone.now() - FRESH

    def keep(self):
        """Keeps the device that changed the password signed in. Call it before saving the new password."""
        self.password_mark = self.user.get_session_auth_hash()
        self.save(update_fields=["password_mark"])


class Identity(models.Model):
    """A way in besides the password: Google, Telegram, GitHub or a confirmed email."""

    class Provider(models.TextChoices):
        GOOGLE = "google", "Google"
        TELEGRAM = "telegram", "Telegram"
        GITHUB = "github", "GitHub"
        EMAIL = "email", "Email"

    user = models.ForeignKey(User, models.CASCADE, related_name="identities", verbose_name="hisob")
    provider = models.CharField("usul", max_length=10, choices=Provider)
    subject = models.CharField(max_length=254, editable=False)
    label = models.CharField("nomi", max_length=254, blank=True)
    created_at = models.DateTimeField("ulangan", auto_now_add=True)

    class Meta:
        verbose_name = "kirish usuli"
        verbose_name_plural = "kirish usullari"
        ordering = ["provider"]
        constraints = [
            models.UniqueConstraint(fields=["provider", "subject"], name="identity_belongs_to_one_user"),
            models.UniqueConstraint(fields=["user", "provider"], name="identity_once_per_user"),
        ]

    def __str__(self):
        return f"{self.get_provider_display()}: {self.label}"


class EmailCode(models.Model):
    """A one-time code sent by email. Only its hash is stored, never the code."""

    flow_hash = models.CharField(max_length=64, unique=True)
    email = models.EmailField()
    code_hash = models.CharField(max_length=64)
    # Empty means a sign-in. Set means this account is confirming its email.
    user = models.ForeignKey(User, models.CASCADE, null=True)
    tries = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    @staticmethod
    def seal(flow, code):
        return salted_hmac("email-code", f"{flow}:{code}", algorithm="sha256").hexdigest()

    @classmethod
    def issue(cls, email, user=None):
        cls.objects.filter(created_at__lte=timezone.now() - CODE_AGE).delete()
        flow, code = secrets.token_urlsafe(24), f"{secrets.randbelow(10**6):06}"
        cls.objects.create(flow_hash=Session.hash(flow), email=email, code_hash=cls.seal(flow, code), user=user)
        return flow, code

    @classmethod
    def redeem(cls, flow, code):
        """Returns and deletes the row if the code is right. After five wrong tries the code is dead."""
        rows = cls.objects.filter(
            flow_hash=Session.hash(flow), tries__lt=CODE_TRIES, created_at__gt=timezone.now() - CODE_AGE
        )
        # The counter goes up before the check, so simultaneous requests can't slip past the limit.
        if not rows.update(tries=models.F("tries") + 1):
            return None
        row = cls.objects.select_related("user").get(flow_hash=Session.hash(flow))
        if not constant_time_compare(row.code_hash, cls.seal(flow, code)):
            return None
        return row if cls.objects.filter(pk=row.pk).delete()[0] else None
