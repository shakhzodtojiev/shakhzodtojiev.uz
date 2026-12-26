from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import NotFound
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from courses.serializers import place
from opensource.serializers import program_of
from portfolio.models import Topic
from portfolio.views import PAGE_SIZE, ContentView

from .models import Quiz
from .serializers import FullQuizSerializer, QuizSerializer, ResultSerializer


class QuizListView(ContentView):
    def get(self, request):
        page = Paginator(self.quizzes(), PAGE_SIZE).get_page(request.query_params.get("page"))
        topics = Topic.objects.filter(quiz__in=Quiz.objects.visible()).distinct()
        return Response(
            {
                "items": QuizSerializer(page.object_list, many=True, context=self.context).data,
                "topics": self.topic_data(topics),
                "page": page.number,
                "pages": page.paginator.num_pages,
            }
        )


class OneQuizView(ContentView):
    def find(self, slug):
        """A draft opens only with its preview link, and can be tried out from there."""
        quiz = get_object_or_404(Quiz.objects.prefetch_related("topics", "questions"), slug=slug)
        self.draft = not Quiz.objects.visible().filter(pk=quiz.pk).exists()
        if self.draft and not quiz.opens_with(self.request.query_params.get("preview", "")):
            raise NotFound
        return quiz


class QuizView(OneQuizView):
    def get(self, request, slug):
        quiz = self.find(slug)
        return Response(
            {
                **FullQuizSerializer(quiz, context=self.context).data,
                "draft": self.draft,
                "lesson": place(self.context, quiz=quiz),
                "program": program_of(quiz, self.context),
            }
        )


class QuizCheckView(OneQuizView):
    """Counts the right answers. Nothing about the visitor or their answers is stored."""

    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "quiz"

    def post(self, request, slug):
        questions = self.find(slug).questions.all()
        given = request.data.get("answers") if isinstance(request.data, dict) else None
        given = given if isinstance(given, dict) else {}

        def answered(question):
            answer = given.get(str(question.pk))
            return type(answer) is int and 0 <= answer < len(question.options("uz"))

        # The right answers aren't given away until every question is answered.
        missing = {str(question.pk): "missing" for question in questions if not answered(question)}
        if missing:
            return Response({"errors": missing}, status=400)
        return Response(
            {
                "score": sum(given[str(question.pk)] == question.correct for question in questions),
                "total": len(questions),
                "questions": ResultSerializer(questions, many=True, context=self.context).data,
            }
        )
