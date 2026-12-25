"""Sign-in with Google, Telegram and GitHub. A method without keys in .env isn't shown on the site."""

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
    """A person confirmed by the provider."""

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


@lru_cache
def key_client(address):
    return jwt.PyJWKClient(address, timeout=TIMEOUT)


class OpenId(Provider):
    """OpenID Connect: the identity arrives in a signed answer (id_token)."""

    issuers: tuple[str, ...] = ()
    keys = ""
    scope = "openid profile"

    def claims(self, id_token):
        """Checks that the provider itself signed the answer and that it was issued for this very site."""
        try:
            key = key_client(self.keys).get_signing_key_from_jwt(id_token).key
            options = {"require": ["exp", "iss", "aud", "sub"], "verify_aud": False}
            # The two servers' clocks can differ by a few seconds.
            claims = jwt.decode(
                id_token, key, algorithms=["RS256", "ES256"], issuer=self.issuers, options=options, leeway=30
            )
        except jwt.PyJWTError as error:
            raise ProviderError(f"{self.name} signature:  {error}") from error
        audience = claims["aud"] if isinstance(claims["aud"], list) else [claims["aud"]]
        if self.client[0] not in map(str, audience):
            raise ProviderError(f"{self.name} answer was issued for another site")
        return claims

    def ask(self, code, verifier):
        """The answer that holds the id_token."""
        return fetch(self.token, self.form(code, verifier) | {"client_secret": self.client[1]})

    def person(self, code, verifier):
        claims = self.claims(self.ask(code, verifier).get("id_token", ""))
        return Person(str(claims["sub"]), claims.get("name") or "", claims.get("preferred_username") or "")


class Google(OpenId):
    """https://developers.google.com/identity/openid-connect/openid-connect

    Email isn't requested: only the name and the account ID arrive, so Google's app review isn't needed either.
    """

    name = "google"
    issuers = ("https://accounts.google.com", "accounts.google.com")
    authorize = "https://accounts.google.com/o/oauth2/v2/auth"
    token = "https://oauth2.googleapis.com/token"
    keys = "https://www.googleapis.com/oauth2/v3/certs"


class Telegram(OpenId):
    """https://core.telegram.org/bots/telegram-login"""

    name = "telegram"
    issuers = ("https://oauth.telegram.org",)
    authorize = "https://oauth.telegram.org/auth"
    token = "https://oauth.telegram.org/token"
    keys = "https://oauth.telegram.org/.well-known/jwks.json"

    def ask(self, code, verifier):
        basic = base64.b64encode(":".join(self.client).encode()).decode()
        return fetch(self.token, self.form(code, verifier), Authorization=f"Basic {basic}")


class GitHub(Provider):
    """https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/authorizing-oauth-apps"""

    name = "github"
    authorize = "https://github.com/login/oauth/authorize"
    token = "https://github.com/login/oauth/access_token"
    # No scope is requested: name and login are public, and the email isn't needed.
    scope = ""

    def person(self, code, verifier):
        answer = fetch(self.token, self.form(code, verifier) | {"client_secret": self.client[1]})
        if not answer.get("access_token"):
            raise ProviderError(f"GitHub: {answer.get('error', 'no token returned')}")
        user = fetch("https://api.github.com/user", Authorization=f"Bearer {answer['access_token']}")
        if not user.get("id"):
            raise ProviderError("GitHub: no user returned")
        return Person(str(user["id"]), user.get("name") or "", user.get("login") or "")


PROVIDERS = {provider.name: provider for provider in (Google(), Telegram(), GitHub())}


def start(provider, user=None):
    """The sign-in address and the signed record that the browser keeps in a cookie."""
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
    """The confirmed person, and the account that started the flow (when it was started to link a method)."""
    try:
        saved = signing.loads(flow, salt="login-flow", max_age=FLOW_SECONDS)
    except signing.BadSignature as error:
        raise ProviderError("The sign-in record is expired or damaged") from error
    if saved["provider"] != provider.name or not constant_time_compare(saved["state"], state) or not code:
        raise ProviderError("The sign-in was started in another window")
    return provider.person(code, saved["verifier"]), saved["user"]
