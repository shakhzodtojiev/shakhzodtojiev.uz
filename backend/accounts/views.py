import logging

from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404
from django.utils.http import urlsafe_base64_decode
from rest_framework.exceptions import NotFound, Throttled
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from . import names, providers
from .api import (
    AddressThrottle,
    DailyMailThrottle,
    ForgotThrottle,
    LoginEverywhereThrottle,
    LoginThrottle,
    MemberView,
    PublicView,
    SessionAuthentication,
    first_code,
    mail_allowed,
    mail_ready,
    refuse,
    text,
)
from .avatars import square
from .backends import find_user
from .mail import send_code, send_reset
from .models import EmailCode, Identity, Member, Session
from .serializers import (
    AccountSerializer,
    CardSerializer,
    EmailSerializer,
    MeSerializer,
    ProfileSerializer,
    SessionSerializer,
    SignupSerializer,
    codes,
)

log = logging.getLogger(__name__)


def device(request):
    return text(request, "device")[:60]


def lang(request):
    return "en" if text(request, "lang") == "en" else "uz"


def weak(password, user):
    """The code of the reason when the password is weak."""
    try:
        validate_password(password, user)
    except ValidationError as error:
        return first_code(error)


def confirm_email(user):
    """The letter provably reached this person. The same confirmation on another account stays where it is."""
    address = user.email.lower()
    if not address or user.identities.filter(provider="email", subject=address).exists():
        return True
    if Identity.objects.filter(provider="email", subject=address).exists():
        return False
    # The email was unconfirmed until now: someone else may have opened the account, so their ways in are closed.
    user.identities.all().delete()
    Identity.objects.create(user=user, provider="email", subject=address, label=user.email)
    return True


def other_ways(user, provider):
    """Whether a way into the account remains once this method is removed."""
    ready = [name for name, item in providers.PROVIDERS.items() if item.ready] + ["email"] * mail_ready()
    return user.has_usable_password() or user.identities.filter(provider__in=ready).exclude(provider=provider).exists()


def join(request, provider, person):
    """Signs the confirmed person in to their account, or opens one for them."""
    found = Identity.objects.select_related("user").filter(provider=provider, subject=person.subject).first()
    if found:
        if not found.user.is_active:
            return refuse(form="blocked")
        return Response({"key": Session.start(found.user, device(request)), "new": False})
    user = User(username=names.free_username(person.handle))
    if provider == "email":
        user.email = person.subject
    user.set_unusable_password()
    try:
        with transaction.atomic():
            user.save()
            # The login came from the provider's handle, so the profile stays hidden until its owner agrees.
            name = (person.name.strip() or user.username)[:60]
            Member.objects.filter(user=user).update(name=name, public=False)
            Identity.objects.create(user=user, provider=provider, subject=person.subject, label=label(person))
    except IntegrityError:
        return refuse(form="again")
    return Response({"key": Session.start(user, device(request)), "new": True}, status=201)


def label(person):
    return person.handle or person.name or person.subject


def connect(user, provider, person):
    """Links a new way in to the signed-in account."""
    owner = Identity.objects.filter(provider=provider, subject=person.subject).first()
    if owner and owner.user_id != user.pk:
        return refuse(form="linked_elsewhere")
    values = {"subject": person.subject, "label": label(person)}
    try:
        with transaction.atomic():
            Identity.objects.update_or_create(user=user, provider=provider, defaults=values)
    except IntegrityError:
        return refuse(form="linked_elsewhere")
    return Response({"linked": provider})


class OptionsView(PublicView):
    def get(self, request):
        ready = {name: provider.ready for name, provider in providers.PROVIDERS.items()}
        return Response({"email": mail_ready(), **ready})


class SignupView(PublicView):
    throttle_scope = "signup"

    def post(self, request):
        form = SignupSerializer(data=request.data)
        if not form.is_valid():
            return refuse(**codes(form))
        data = form.validated_data
        user = User(username=data["username"], email=data["email"], first_name=data["name"])
        if code := weak(data["password"], user):
            return refuse(password=code)
        # The name lives only in the profile, above it was needed for the password similarity check.
        user.first_name = ""
        user.set_password(data["password"])
        try:
            with transaction.atomic():
                user.save()
                Member.objects.filter(user=user).update(name=data["name"])
        except IntegrityError:
            return refuse(username="taken")
        return Response({"key": Session.start(user, device(request))}, status=201)


class LoginView(PublicView):
    throttle_classes = [ScopedRateThrottle, LoginThrottle, LoginEverywhereThrottle]
    throttle_scope = "login"

    def post(self, request):
        login, password = text(request, "login"), text(request, "password")
        user = authenticate(request, username=login, password=password)
        if user:
            return Response({"key": Session.start(user, device(request))})
        # Only someone who knows the password is told that the account is blocked.
        blocked = find_user(login)
        if blocked and not blocked.is_active and blocked.check_password(password):
            return refuse(form="blocked")
        return refuse(form="wrong")


class ForgotView(PublicView):
    throttle_classes = [ScopedRateThrottle, DailyMailThrottle, ForgotThrottle]
    throttle_scope = "forgot"

    def post(self, request):
        """The answer is the same when no account is found."""
        user = find_user(text(request, "login"))
        if mail_ready() and user and user.is_active and user.email and mail_allowed(request, self):
            send_reset(user, lang(request))
        return Response(status=202)


class ResetView(PublicView):
    throttle_scope = "reset"

    def post(self, request):
        try:
            user = User.objects.get(pk=urlsafe_base64_decode(text(request, "uid")).decode(), is_active=True)
        except (ValueError, OverflowError, User.DoesNotExist):
            return refuse(form="expired")
        if not default_token_generator.check_token(user, text(request, "token")):
            return refuse(form="expired")
        password = text(request, "password")
        if code := weak(password, user):
            return refuse(password=code)
        with transaction.atomic():
            user.set_password(password)
            user.save(update_fields=["password"])
            confirm_email(user)
        return Response({"key": Session.start(user, device(request))})


class CardView(PublicView):
    """The public profile. Hidden and blocked accounts look missing."""

    def get(self, request, username):
        if "\0" in username:
            raise NotFound
        members = Member.objects.select_related("user").filter(public=True, user__is_active=True)
        return Response(CardSerializer(get_object_or_404(members, user__username__iexact=username)).data)


class ProviderStartView(PublicView):
    throttle_scope = "provider"

    def post(self, request, name):
        provider = providers.PROVIDERS.get(name)
        if not provider or not provider.ready:
            raise NotFound
        return Response(providers.start(provider))


class ProviderFinishView(PublicView):
    """Both signing in and linking to an account finish here. The signed record says which one it is."""

    authentication_classes = [SessionAuthentication]
    throttle_scope = "provider"

    def post(self, request, name):
        provider = providers.PROVIDERS.get(name)
        if not provider or not provider.ready:
            raise NotFound
        try:
            person, owner = providers.finish(provider, text(request, "flow"), text(request, "state"), text(request, "code"))
        except providers.ProviderError as error:
            log.warning("Sign-in with %s: %s", name, error)
            return refuse(form="provider")
        if owner is None:
            return join(request, name, person)
        if request.user.pk != owner:
            return refuse(form="provider")
        return connect(request.user, name, person)


class CodeView(PublicView):
    """Sends a sign-in code by email."""

    throttle_classes = [ScopedRateThrottle, DailyMailThrottle, AddressThrottle]
    throttle_scope = "code"

    def post(self, request):
        if not mail_ready():
            raise NotFound
        form = EmailSerializer(data=request.data)
        if not form.is_valid():
            return refuse(**codes(form))
        if not mail_allowed(request, self):
            raise Throttled
        email = form.validated_data["email"].lower()
        flow, code = EmailCode.issue(email)
        send_code(email, code, lang(request))
        return Response({"flow": flow}, status=201)


class ConfirmView(PublicView):
    throttle_scope = "confirm"

    def post(self, request):
        row = EmailCode.redeem(text(request, "flow"), text(request, "code").replace(" ", ""))
        if row is None or row.user_id:
            return refuse(code="wrong")
        known = Identity.objects.filter(provider="email", subject=row.email).exists()
        if not known and User.objects.filter(email__iexact=row.email).exists():
            # This email is on an account but was never confirmed. Its owner can get in by resetting the password.
            return refuse(form="unconfirmed")
        return join(request, "email", providers.Person(row.email, "", ""))


class MeView(MemberView):
    def answer(self, request):
        data = MeSerializer(request.user.member).data
        # The admin panel address is sent only to an admin.
        data["admin"] = f"/{settings.ADMIN_PATH}/" if request.user.is_staff else None
        return Response(data)

    def get(self, request):
        return self.answer(request)

    def patch(self, request):
        form = ProfileSerializer(request.user.member, data=request.data, partial=True)
        if not form.is_valid():
            return refuse(**codes(form))
        form.save()
        return self.answer(request)


class AvatarView(MemberView):
    parser_classes = [MultiPartParser]
    throttle_scope = "avatar"

    def put(self, request):
        file = request.FILES.get("avatar")
        if not file:
            return refuse(avatar="required")
        try:
            image = square(file)
        except ValidationError as error:
            return refuse(avatar=error.code)
        request.user.member.avatar.save("avatar.webp", image)
        return Response(status=204)

    def delete(self, request):
        member = request.user.member
        member.avatar = ""
        member.save(update_fields=["avatar"])
        return Response(status=204)


class GuardedView(MemberView):
    """Asks for the current password before a major change, so an unattended device can't take the account."""

    throttle_scope = "guarded"

    def wrong_password(self, request):
        if not request.user.has_usable_password():
            # An account without a password must have signed in recently instead.
            return None if request.auth.fresh else refuse(form="reauth")
        if not request.user.check_password(text(request, "current")):
            return refuse(current="wrong")


class AccountView(GuardedView):
    def patch(self, request):
        if wrong := self.wrong_password(request):
            return wrong
        user = request.user
        form = AccountSerializer(data=request.data, context={"user": user})
        if not form.is_valid():
            return refuse(**codes(form))
        user.username, user.email = form.validated_data["username"], form.validated_data["email"]
        old = user.identities.filter(provider="email").exclude(subject=user.email.lower())
        if old.exists() and not other_ways(user, "email"):
            return refuse(form="last")
        try:
            with transaction.atomic():
                user.save(update_fields=["username", "email"])
                # The new email isn't confirmed yet, and the old one no longer signs in.
                old.delete()
        except IntegrityError:
            return refuse(username="taken")
        return Response(status=204)


class PasswordView(GuardedView):
    def post(self, request):
        if wrong := self.wrong_password(request):
            return wrong
        password = text(request, "password")
        if code := weak(password, request.user):
            return refuse(password=code)
        request.user.set_password(password)
        with transaction.atomic():
            request.auth.keep()
            request.user.save(update_fields=["password"])
        return Response(status=204)


class ConnectView(GuardedView):
    """Starts linking Google, Telegram or GitHub (POST) or removes any method (DELETE)."""

    def post(self, request, name):
        provider = providers.PROVIDERS.get(name)
        if not provider or not provider.ready:
            raise NotFound
        return self.wrong_password(request) or Response(providers.start(provider, request.user))

    def delete(self, request, name):
        if wrong := self.wrong_password(request):
            return wrong
        if not other_ways(request.user, name):
            return refuse(form="last")
        request.user.identities.filter(provider=name).delete()
        return Response(status=204)


class MyCodeView(MemberView):
    """A code for confirming your own email."""

    throttle_classes = [ScopedRateThrottle, DailyMailThrottle]
    throttle_scope = "code"

    def post(self, request):
        if not mail_ready() or not request.user.email:
            raise NotFound
        if not mail_allowed(request, self):
            raise Throttled
        flow, code = EmailCode.issue(request.user.email.lower(), request.user)
        send_code(request.user.email, code, lang(request))
        return Response({"flow": flow}, status=201)


class MyConfirmView(MemberView):
    throttle_scope = "confirm"

    def post(self, request):
        user = request.user
        row = EmailCode.redeem(text(request, "flow"), text(request, "code").replace(" ", ""))
        if row is None or row.user_id != user.pk or row.email != user.email.lower():
            return refuse(code="wrong")
        return connect(user, "email", providers.Person(row.email, "", user.email))


class RemoveView(GuardedView):
    def post(self, request):
        if wrong := self.wrong_password(request):
            return wrong
        # Admins can't delete themselves on the site and leave it without anyone in charge.
        if request.user.is_staff:
            return refuse(form="staff")
        request.user.delete()
        return Response(status=204)


class SessionsView(MemberView):
    def get(self, request):
        sessions = Session.alive().filter(user=request.user)
        return Response(SessionSerializer(sessions, many=True, context={"current": request.auth}).data)

    def delete(self, request):
        """Signs out every device but this one."""
        Session.objects.filter(user=request.user).exclude(pk=request.auth.pk).delete()
        return Response(status=204)


class SessionView(MemberView):
    def delete(self, request, pk):
        get_object_or_404(Session, pk=pk, user=request.user).delete()
        return Response(status=204)


class LogoutView(MemberView):
    def post(self, request):
        request.auth.delete()
        return Response(status=204)
