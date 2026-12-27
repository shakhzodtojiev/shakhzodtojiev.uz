from rest_framework import serializers

from portfolio.serializers import TranslatedField

from .models import Lab


class LabSerializer(serializers.ModelSerializer):
    title = TranslatedField()
    text = TranslatedField()
    hint = TranslatedField()
    checks = serializers.ReadOnlyField(source="check_list")
    # Without a translation the text is Uzbek, and the page marks its language.
    lang = serializers.SerializerMethodField()

    class Meta:
        model = Lab
        fields = ["id", "title", "text", "code", "checks", "output", "hint", "solution", "lang"]

    def get_lang(self, lab):
        return "en" if self.context["lang"] == "en" and lab.title_en and lab.text_en else "uz"
