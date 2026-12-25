"""Login va ijtimoiy tarmoq nomlari qoidalari."""

import re
import secrets

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError

USERNAME = re.compile(r"[a-z][a-z0-9_]{2,29}")
TELEGRAM = re.compile(r"[A-Za-z][A-Za-z0-9_]{3,31}")
GITHUB = re.compile(r"[A-Za-z0-9](?:-?[A-Za-z0-9]){0,38}")

# Bu nomlarni faqat sayt egasi (superuser) oladi: boshqa odam ular bilan o'zini sayt egasi yoki
# yordam xizmati qilib ko'rsatishi mumkin.
RESERVED = {
    *("admin", "administrator", "moderator", "moder", "support", "yordam", "help", "info", "root", "system"),
    *("sayt", "site", "owner", "staff", "security", "official", "rasmiy", "api", "www", "mail", "null", "undefined"),
    *("shakhzod", "shakhzodtojiev", "shakhzod_tojiev", "shaxzod", "shaxzodtojiyev", "shaxzod_tojiyev"),
}


def clean_username(value, user=None):
    """Loginni kichik harfga o'tkazadi va band emasligini tekshiradi."""
    value = value.strip().lower()
    if user and value == user.username.lower():
        return user.username
    if not USERNAME.fullmatch(value):
        raise ValidationError("Login lotin harfidan boshlansin, 3-30 ta harf, raqam yoki _ bo'lsin.", "invalid")
    if value in RESERVED and not (user and user.is_superuser):
        raise ValidationError("Bu nom sayt egasi uchun saqlangan.", "reserved")
    if User.objects.filter(username__iexact=value).exists():
        raise ValidationError("Bu login band.", "taken")
    return value


def clean_handle(value, pattern, host):
    """`@nom`, `nom` yoki to'liq havoladan faqat nomni oladi."""
    value = re.sub(rf"^(?:https?://)?(?:www\.)?{re.escape(host)}/", "", value.strip()).lstrip("@").rstrip("/")
    if value and not pattern.fullmatch(value):
        raise ValidationError("Nom noto'g'ri yozilgan.", "invalid")
    return value


def telegram(value):
    return clean_handle(value, TELEGRAM, "t.me")


def github(value):
    return clean_handle(value, GITHUB, "github.com")


def free_username(handle=""):
    """Tashqi xizmatdan kirgan odamga login: o'sha yerdagi nomi yoki tasodifiysi. Uni sozlamalarda almashtirsa bo'ladi."""
    base = re.sub(r"[^a-z0-9_]", "_", handle.lower())[:24]
    for name in (base, *(f"{base}_{secrets.randbelow(10**4):04}" for _ in range(5))):
        try:
            return clean_username(name)
        except ValidationError:
            continue
    return f"user_{secrets.token_hex(5)}"
