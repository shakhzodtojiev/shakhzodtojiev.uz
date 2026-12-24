"""Sayt bilan ishlaydigan umumiy qismlar: kirish kaliti, cheklovlar va xato kodlari."""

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
    """So'rovdan faqat matn olinadi, boshqa turdagi qiymat bo'sh hisoblanadi."""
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
    """Bir manzildan bitta hisobning parolini terib ko'rishga qarshi."""

    scope = "login_name"
    everywhere = False

    def get_cache_key(self, request, view):
        ident = digest(text(request, "login"))
        if not self.everywhere:
            ident += self.get_ident(request)
        return self.cache_format % {"scope": self.scope, "ident": ident}


class LoginEverywhereThrottle(LoginThrottle):
    """Ko'p manzildan terib ko'rishga qarshi. Chegarasi baland: begona odam egasining kirishini to'sib qo'yolmaydi."""

    scope = "login_everywhere"
    everywhere = True


class ForgotThrottle(LoginThrottle):
    scope = "forgot_name"
    everywhere = True


class AddressThrottle(SimpleRateThrottle):
    """Bitta emailga ketma-ket xat yuborilmaydi."""

    scope = "mail_address"

    def get_cache_key(self, request, view):
        return self.cache_format % {"scope": self.scope, "ident": digest(text(request, "email"))}


class DailyMailThrottle(SimpleRateThrottle):
    """Bir manzil butun saytning kunlik xatlarini ishlatib qo'ymaydi."""

    scope = "mail_daily"

    def get_cache_key(self, request, view):
        return self.cache_format % {"scope": self.scope, "ident": self.get_ident(request)}


class AllMailThrottle(SimpleRateThrottle):
    scope = "mail_all"

    def get_cache_key(self, request, view):
        return self.cache_format % {"scope": self.scope, "ident": "all"}


def mail_allowed(request, view):
    """Butun sayt bo'yicha kunlik chegara, pochta xizmati hisobni to'xtatib qo'ymasligi uchun.

    Faqat xat rostdan ketadigan joyda chaqiriladi, shunda bekor so'rovlar chegarani yemaydi.
    """
    return AllMailThrottle().allow_request(request, view)


def mail_ready():
    return bool(settings.EMAIL_HOST)


def refuse(status=400, **errors):
    """Matnni sayt o'z tilida yozadi, shuning uchun faqat kod qaytadi: {"errors": {"username": "taken"}}"""
    return Response({"errors": errors}, status=status)


def first_code(error: ValidationError):
    return error.error_list[0].code or "invalid"


class FirstRefusal:
    """Birinchi rad etgan cheklovda to'xtaydi: rad etilgan so'rov qolgan sanoqlarni oshirmaydi."""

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
