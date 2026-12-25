"""Shared parts of the site API: the session key, rate limits and error codes."""

import hashlib

from django.conf import settings
from django.core.exceptions import ValidationError
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle, SimpleRateThrottle
from rest_framework.views import APIView

from .models import Session


def text(request, name):
    """Only text is taken from the request, a value of any other type counts as empty."""
    value = request.data.get(name) if isinstance(request.data, dict) else None
    return value.replace("\0", "") if isinstance(value, str) else ""


def digest(value):
    return hashlib.sha256(value.strip().lower().encode()).hexdigest()


class SessionAuthentication(BaseAuthentication):
    def authenticate(self, request):
        kind, _, key = request.headers.get("Authorization", "").partition(" ")
        if kind != "Bearer" or not key:
            return None
        session = Session.find(key)
        if session is None:
            raise AuthenticationFailed
        return session.user, session

    def authenticate_header(self, request):
        return "Bearer"


class LoginThrottle(SimpleRateThrottle):
    """Stops guessing one account's password from one address."""

    scope = "login_name"
    everywhere = False

    def get_cache_key(self, request, view):
        ident = digest(text(request, "login"))
        if not self.everywhere:
            ident += self.get_ident(request)
        return self.cache_format % {"scope": self.scope, "ident": ident}


class LoginEverywhereThrottle(LoginThrottle):
    """Stops guessing from many addresses. The limit is high, so a stranger can't lock the owner out."""

    scope = "login_everywhere"
    everywhere = True


class ForgotThrottle(LoginThrottle):
    scope = "forgot_name"
    everywhere = True


class AddressThrottle(SimpleRateThrottle):
    """One mailbox doesn't get letter after letter."""

    scope = "mail_address"

    def get_cache_key(self, request, view):
        return self.cache_format % {"scope": self.scope, "ident": digest(text(request, "email"))}


class DailyMailThrottle(SimpleRateThrottle):
    """One address can't use up the whole site's letters for the day."""

    scope = "mail_daily"

    def get_cache_key(self, request, view):
        return self.cache_format % {"scope": self.scope, "ident": self.get_ident(request)}


class AllMailThrottle(SimpleRateThrottle):
    scope = "mail_all"

    def get_cache_key(self, request, view):
        return self.cache_format % {"scope": self.scope, "ident": "all"}


def mail_allowed(request, view):
    """Daily limit for the whole site, so the mail provider doesn't suspend the account.

    Called only where a letter really goes out, so refused requests don't eat into the limit.
    """
    return AllMailThrottle().allow_request(request, view)


def mail_ready():
    return bool(settings.EMAIL_HOST)


def refuse(status=400, **errors):
    """The site words the message in its own language, so only a code is returned: {"errors": {"username": "taken"}}"""
    return Response({"errors": errors}, status=status)


def first_code(error: ValidationError):
    return error.error_list[0].code or "invalid"


class FirstRefusal:
    """Stops at the first limit that refuses: a refused request doesn't raise the other counters."""

    def check_throttles(self, request):
        for throttle in self.get_throttles():
            if not throttle.allow_request(request, self):
                self.throttled(request, throttle.wait())


class PublicView(FirstRefusal, APIView):
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]


class MemberView(FirstRefusal, APIView):
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]
