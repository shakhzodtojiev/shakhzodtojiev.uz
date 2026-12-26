from rest_framework import serializers

from portfolio.serializers import TopicSerializer, TranslatedField

from .models import Question, Quiz, Score


class QuizSerializer(serializers.ModelSerializer):
    title = TranslatedField()
    summary = TranslatedField()
    topics = TopicSerializer(many=True)
    questions = serializers.SerializerMethodField()
    # Without a full translation the quiz is Uzbek, and the page marks its language.
    lang = serializers.SerializerMethodField()

    class Meta:
        model = Quiz
        fields = ["slug", "title", "summary", "topics", "questions", "lang", "published_at"]

    def get_questions(self, quiz):
        return len(quiz.questions.all())

    def get_lang(self, quiz):
        translated = quiz.title_en and all(question.text_en for question in quiz.questions.all())
        return "en" if self.context["lang"] == "en" and translated else "uz"


class QuestionSerializer(serializers.ModelSerializer):
    """Says nothing about which answer is right: that comes only after the quiz is handed in."""

    text = TranslatedField()
    options = serializers.SerializerMethodField()

    class Meta:
        model = Question
        fields = ["id", "text", "options"]

    def get_options(self, question):
        return question.options(self.context["lang"])


class FullQuizSerializer(QuizSerializer):
    questions = QuestionSerializer(many=True)


class ResultSerializer(serializers.ModelSerializer):
    explanation = TranslatedField()

    class Meta:
        model = Question
        fields = ["id", "correct", "explanation"]


class QuizNameSerializer(QuizSerializer):
    class Meta(QuizSerializer.Meta):
        fields = ["slug", "title", "lang"]


class ScoreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Score
        fields = ["first", "best", "total", "last_at"]

    def to_representation(self, score):
        return {**QuizNameSerializer(score.quiz, context=self.context).data, **super().to_representation(score)}
