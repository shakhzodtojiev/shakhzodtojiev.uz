from rest_framework import serializers

from portfolio.serializers import TranslatedField

from .models import Task


class TaskSerializer(serializers.ModelSerializer):
    title = TranslatedField()
    text = TranslatedField()
    lang = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = ["id", "kind", "project", "title", "text", "url", "easy", "lang"]

    def get_lang(self, task):
        return "en" if self.context["lang"] == "en" and task.title_en else "uz"
