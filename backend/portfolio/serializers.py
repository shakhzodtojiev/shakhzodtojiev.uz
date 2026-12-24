from rest_framework import serializers

from .models import Link, Message, Profile, Project


class TranslatedField(serializers.Field):
    """`<nom>_en` bo'sh bo'lsa, o'zbekchasini qaytaradi."""

    def __init__(self, **kwargs):
        super().__init__(source="*", read_only=True, **kwargs)

    def to_representation(self, obj):
        name = self.field_name
        translated = getattr(obj, f"{name}_{self.context['lang']}")
        return translated or getattr(obj, f"{name}_uz")


class ProfileSerializer(serializers.ModelSerializer):
    title = TranslatedField()
    intro = TranslatedField()
    about = TranslatedField()

    class Meta:
        model = Profile
        fields = ["name", "title", "intro", "about"]


class LinkSerializer(serializers.ModelSerializer):
    class Meta:
        model = Link
        fields = ["label", "url"]


class ProjectSerializer(serializers.ModelSerializer):
    summary = TranslatedField()
    description = TranslatedField()

    class Meta:
        model = Project
        fields = [
            "id",
            "name",
            "summary",
            "description",
            "stack",
            "status",
            "units",
            "repo_url",
            "live_url",
        ]


class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ["name", "contact", "text"]
