from rest_framework import serializers

from courses.serializers import link
from portfolio.serializers import CoverField, TopicSerializer, TranslatedField
from quizzes.models import Quiz

from .models import Program


class ProgramSerializer(serializers.ModelSerializer):
    title = TranslatedField()
    summary = TranslatedField()
    topics = TopicSerializer(many=True)
    # Without a translation the text is Uzbek, and the page marks its language.
    lang = serializers.SerializerMethodField()

    class Meta:
        model = Program
        fields = ["slug", "title", "summary", "replaces", "license", "topics", "lang", "published_at"]

    def get_lang(self, program):
        # The name of a program is often the same in both languages, so the text decides.
        return "en" if self.context["lang"] == "en" and program.body_en else "uz"


class FullProgramSerializer(ProgramSerializer):
    body = TranslatedField()
    install = TranslatedField()
    cover = CoverField()
    quiz = serializers.SerializerMethodField()
    author = serializers.SerializerMethodField()

    class Meta(ProgramSerializer.Meta):
        fields = [
            *ProgramSerializer.Meta.fields,
            *["body", "install", "cover", "site_url", "repo_url", "tested_version", "tested_at"],
            *["quiz", "video_url", "author", "updated_at"],
        ]

    def get_author(self, program):
        """A reader who wrote the page. null means the owner did."""
        return {"name": program.author_name, "github": program.author_github} if program.author_name else None

    def get_quiz(self, program):
        return link(Quiz.objects.visible().filter(pk=program.quiz_id).first(), self.context)


def program_of(quiz, context):
    """The published program a quiz belongs to, so the quiz can lead back to it."""
    return link(Program.objects.visible().filter(quiz=quiz).first(), context)
