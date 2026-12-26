from django.core.exceptions import ValidationError as DjangoError
from django.core.validators import URLValidator
from django.urls import reverse
from rest_framework import serializers

from . import names
from .models import Member, Session


def coded(check):
    """Turns the code of a Django validation error into an API error."""

    def run(value, *args):
        try:
            return check(value, *args)
        except DjangoError as error:
            raise serializers.ValidationError(error.message, code=error.code) from error

    return run


def one_line(value):
    return " ".join(value.split())


def author(user):
    """Who wrote a comment or stands in the ranking."""
    member = user.member
    return {
        # null for a hidden profile that has no name yet.
        "name": member.shown_name,
        "avatar": reverse("media", args=[member.avatar.name]) if member.avatar else None,
        # A hidden profile's address and login aren't revealed here either.
        "username": user.username if member.public else None,
        "owner": user.is_superuser,
    }


class CardSerializer(serializers.ModelSerializer):
    """The public profile. The email is never added here."""

    username = serializers.CharField(source="user.username")
    joined = serializers.DateTimeField(source="user.date_joined")
    owner = serializers.BooleanField(source="user.is_superuser")
    avatar = serializers.SerializerMethodField()

    class Meta:
        model = Member
        fields = [
            *("username", "name", "avatar", "work", "city", "about"),
            *("website", "telegram", "github", "public", "joined", "owner"),
        ]

    def get_avatar(self, member):
        return reverse("media", args=[member.avatar.name]) if member.avatar else None


class MeSerializer(CardSerializer):
    email = serializers.EmailField(source="user.email")
    staff = serializers.BooleanField(source="user.is_staff")
    shown_name = serializers.CharField()
    has_password = serializers.SerializerMethodField()
    identities = serializers.SerializerMethodField()

    class Meta(CardSerializer.Meta):
        fields = [*CardSerializer.Meta.fields, "ranked", "email", "staff", "shown_name", "has_password", "identities"]

    def get_has_password(self, member):
        return member.user.has_usable_password()

    def get_identities(self, member):
        """{"telegram": "ali", "email": "ali@example.com"}"""
        return dict(member.user.identities.values_list("provider", "label"))


class ProfileSerializer(serializers.ModelSerializer):
    website = serializers.CharField(max_length=200, allow_blank=True, required=False)

    class Meta:
        model = Member
        fields = ["name", "work", "city", "about", "website", "telegram", "github", "public", "ranked"]

    def validate_website(self, value):
        if value and "://" not in value:
            value = f"https://{value}"
        if len(value) > Member._meta.get_field("website").max_length:
            raise serializers.ValidationError("Manzil juda uzun.", code="max_length")
        if value:
            coded(URLValidator(["http", "https"]))(value)
        return value

    def validate_name(self, value):
        return one_line(value)

    def validate_work(self, value):
        return one_line(value)

    def validate_city(self, value):
        return one_line(value)

    def validate_telegram(self, value):
        return coded(names.telegram)(value)

    def validate_github(self, value):
        return coded(names.github)(value)


class SignupSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=60)
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField(allow_blank=True, max_length=254, required=False, default="")
    password = serializers.CharField(max_length=256, trim_whitespace=False)

    def validate_name(self, value):
        return one_line(value)

    def validate_username(self, value):
        return coded(names.clean_username)(value)


class AccountSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField(allow_blank=True, max_length=254)

    def validate_username(self, value):
        return coded(names.clean_username)(value, self.context["user"])


class EmailSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)


class SessionSerializer(serializers.ModelSerializer):
    current = serializers.SerializerMethodField()

    class Meta:
        model = Session
        fields = ["id", "device", "created_at", "seen_at", "current"]

    def get_current(self, session):
        return session.pk == self.context["current"].pk


def codes(serializer):
    return {field: details[0].code for field, details in serializer.errors.items()}
