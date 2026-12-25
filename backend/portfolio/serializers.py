from django.urls import reverse
from rest_framework import serializers

from .models import Link, Message, Post, Profile, Project, Topic


class TranslatedField(serializers.Field):
    """Returns the Uzbek text when `<name>_en` is empty."""

    def __init__(self, **kwargs):
        super().__init__(source="*", read_only=True, **kwargs)

    def to_representation(self, obj):
        name = self.field_name
        translated = getattr(obj, f"{name}_{self.context['lang']}")
        return translated or getattr(obj, f"{name}_uz")


class CoverField(serializers.Field):
    def __init__(self):
        super().__init__(source="*", read_only=True)

    def to_representation(self, obj):
        if not obj.cover:
            return None
        url = reverse("media", args=[obj.cover.name])
        return {"url": url, "width": obj.cover_width, "height": obj.cover_height}


class ProfileSerializer(serializers.ModelSerializer):
    headline = TranslatedField()
    title = TranslatedField()
    intro = TranslatedField()
    about = TranslatedField()
    photo = CoverField()

    class Meta:
        model = Profile
        fields = ["name", "headline", "title", "intro", "about", "photo"]


class LinkSerializer(serializers.ModelSerializer):
    class Meta:
        model = Link
        fields = ["label", "url"]


class TopicSerializer(serializers.ModelSerializer):
    name = TranslatedField()

    class Meta:
        model = Topic
        fields = ["slug", "name"]


class ProjectSerializer(serializers.ModelSerializer):
    summary = TranslatedField()
    description = TranslatedField()
    cover = CoverField()

    class Meta:
        model = Project
        fields = ["id", "name", "summary", "description", "stack", "status", "cover", "repo_url", "live_url"]


class PostSerializer(serializers.ModelSerializer):
    title = TranslatedField()
    summary = TranslatedField()
    cover = CoverField()
    topics = TopicSerializer(many=True)
    minutes = serializers.SerializerMethodField()
    # Without a translation the text is Uzbek, and the page marks its language.
    lang = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = ["slug", "kind", "title", "summary", "cover", "topics", "minutes", "lang", "published_at"]

    def get_minutes(self, post):
        return post.minutes(self.context["lang"])

    def get_lang(self, post):
        return "en" if self.context["lang"] == "en" and post.title_en and post.body_en else "uz"


class DiscussionSerializer(PostSerializer):
    comments = serializers.IntegerField(source="comment_count")
    active_at = serializers.DateTimeField()

    class Meta(PostSerializer.Meta):
        fields = [*PostSerializer.Meta.fields, "comments", "active_at"]


class FullPostSerializer(PostSerializer):
    body = TranslatedField()

    class Meta(PostSerializer.Meta):
        fields = [*PostSerializer.Meta.fields, "body", "updated_at"]


class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ["name", "contact", "text"]
