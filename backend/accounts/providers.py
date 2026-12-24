"""Telegram va GitHub orqali kirish. Kalitlari .env da yo'q usul saytda ko'rinmaydi."""

import base64
import hashlib
import json
import secrets
from dataclasses import dataclass
from functools import lru_cache
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import jwt
from django.conf import settings
from django.core import signing
from django.utils.crypto import constant_time_compare

FLOW_SECONDS = 600
TIMEOUT = 10


class ProviderError(Exception):
    pass


@dataclass
class Person:
    """Tashqi xizmat tasdiqlagan odam."""

    subject: str
    name: str
    handle: str


def fetch(url, data=None, **headers):
    headers = {"Accept": "application/json", "User-Agent": "shakhzodtojiev.uz"} | headers
    body = urlencode(data).encode() if data else None
    try:
        with urlopen(Request(url, body, headers), timeout=TIMEOUT) as response:
            return json.load(response)
    except (OSError, ValueError) as error:
        raise ProviderError(f"{url}: {error}") from error


class Provider:
    name = authorize = token = scope = ""

    @property
    def client(self):
        return settings.LOGIN_PROVIDERS[self.name]

    @property
    def ready(self):
        return all(self.client)

    @property
    def callback(self):
        return f"{settings.PUBLIC_URL}/auth/{self.name}/callback"

    def form(self, code, verifier):
        client_id, _ = self.client
        return {
            "grant_type": "authorization_code",
            "client_id": client_id,
            "code": code,
            "code_verifier": verifier,
            "redirect_uri": self.callback,
        }

    def person(self, code, verifier) -> Person:
        raise NotImplementedError


class Telegram(Provider):
    """https://core.telegram.org/bots/telegram-login"""

    name = "telegram"
    issuer = "https://oauth.telegram.org"
    authorize = f"{issuer}/auth"
    token = f"{issuer}/token"
    keys = f"{issuer}/.well-known/jwks.json"
    scope = "openid profile"

    @staticmethod
    @lru_cache
    def key_client():
        return jwt.PyJWKClient(Telegram.keys, timeout=TIMEOUT)

    def claims(self, id_token):
        """Javobni Telegram imzolaganini va u aynan shu saytga berilganini tekshiradi."""
        try:
            key = self.key_client().get_signing_key_from_jwt(id_token).key
            options = {"require": ["exp", "iss", "aud", "sub"], "verify_aud": False}
            claims = jwt.decode(id_token, key, algorithms=["RS256", "ES256"], issuer=self.issuer, options=options)
        except jwt.PyJWTError as error:
            raise ProviderError(f"Telegram imzosi: {error}") from error
        audience = claims["aud"] if isinstance(claims["aud"], list) else [claims["aud"]]
        if self.client[0] not in map(str, audience):
            raise ProviderError("Telegram javobi boshqa sayt uchun berilgan")
        return claims

    def person(self, code, verifier):
        basic = base64.b64encode(":".join(self.client).encode()).decode()
        answer = fetch(self.token, self.form(code, verifier), Authorization=f"Basic {basic}")
        claims = self.claims(answer.get("id_token", ""))
        return Person(str(claims["sub"]), claims.get("name") or "", claims.get("preferred_username") or "")


class GitHub(Provider):
    """https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/authorizing-oauth-apps"""

    name = "github"
    authorize = "https://github.com/login/oauth/authorize"
    token = "https://github.com/login/oauth/access_token"
    # Ruxsat so'ralmaydi: ism va login ochiq ma'lumot, email kerak emas.
    scope = ""

    def person(self, code, verifier):
        answer = fetch(self.token, self.form(code, verifier) | {"client_secret": self.client[1]})
        if not answer.get("access_token"):
            raise ProviderError(f"GitHub: {answer.get('error', 'kalit bermadi')}")
        user = fetch("https://api.github.com/user", Authorization=f"Bearer {answer['access_token']}")
        if not user.get("id"):
            raise ProviderError("GitHub: foydalanuvchi qaytmadi")
        return Person(str(user["id"]), user.get("name") or "", user.get("login") or "")


PROVIDERS = {provider.name: provider for provider in (Telegram(), GitHub())}


def start(provider, user=None):
    """Kirish manzili va brauzer cookie'sida turadigan imzolangan yozuv."""
    state, verifier = secrets.token_urlsafe(24), secrets.token_urlsafe(48)
    digest = hashlib.sha256(verifier.encode()).digest()
    query = {
        "client_id": provider.client[0],
        "redirect_uri": provider.callback,
        "response_type": "code",
        "state": state,
        "code_challenge": base64.urlsafe_b64encode(digest).rstrip(b"=").decode(),
        "code_challenge_method": "S256",
    }
    if provider.scope:
        query["scope"] = provider.scope
    flow = {"provider": provider.name, "state": state, "verifier": verifier, "user": user.pk if user else None}
    return {"url": f"{provider.authorize}?{urlencode(query)}", "flow": signing.dumps(flow, salt="login-flow")}


def finish(provider, flow, state, code):
    """Tasdiqlangan odam va kirishni boshlagan hisob (u bog'lash uchun boshlangan bo'lsa)."""
    try:
        saved = signing.loads(flow, salt="login-flow", max_age=FLOW_SECONDS)
    except signing.BadSignature as error:
        raise ProviderError("Kirish yozuvi eskirgan yoki buzilgan") from error
    if saved["provider"] != provider.name or not constant_time_compare(saved["state"], state) or not code:
        raise ProviderError("Kirish boshqa oynada boshlangan")
    return provider.person(code, saved["verifier"]), saved["user"]
