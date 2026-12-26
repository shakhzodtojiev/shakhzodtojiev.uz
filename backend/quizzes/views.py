from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import NotFound
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from accounts.api import MemberView, PublicView, SessionAuthentication
from accounts.models import Member
from accounts.serializers import author
from courses.serializers import place
from opensource.serializers import program_of
from portfolio.models import Topic
from portfolio.views import PAGE_SIZE, ContentView

from .models import Question, Quiz, Score
from .serializers import FullQuizSerializer, QuizSerializer, ResultSerializer, ScoreSerializer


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
    """Counts the right answers. A signed-in member's result is kept, the answers never are."""

    authentication_classes = [SessionAuthentication]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "quiz"

    def post(self, request, slug):
        quiz = self.find(slug)
        questions = quiz.questions.all()
        given = request.data.get("answers") if isinstance(request.data, dict) else None
        given = given if isinstance(given, dict) else {}

        def answered(question):
            answer = given.get(str(question.pk))
            return type(answer) is int and 0 <= answer < len(question.options("uz"))

        # The right answers aren't given away until every question is answered.
        missing = {str(question.pk): "missing" for question in questions if not answered(question)}
        if missing:
            return Response({"errors": missing}, status=400)
        points = sum(given[str(question.pk)] == question.correct for question in questions)
        saved = None
        if request.user.is_authenticated and not self.draft:
            saved = "first" if Score.record(request.user, quiz, points, len(questions)) else "again"
        return Response(
            {
                "score": points,
                "total": len(questions),
                "saved": saved,
                "questions": ResultSerializer(questions, many=True, context=self.context).data,
            }
        )


RANKING_SIZE = 100


def points_of(user):
    return sum(Score.objects.shown().filter(user=user).values_list("first", flat=True))


class RankingView(PublicView):
    """Members who agreed to show their results. Equal points share a place."""

    def get(self, request):
        rows = list(Score.objects.ranking()[:RANKING_SIZE])
        users = User.objects.select_related("member").in_bulk([row["user"] for row in rows])
        items, place = [], 0
        for number, row in enumerate(rows, 1):
            if not items or row["points"] < items[-1]["points"]:
                place = number
            person = author(users[row["user"]])
            items.append({"place": place, "author": person, "points": row["points"], "quizzes": row["quizzes"]})
        return Response({"items": items, "most": Question.objects.filter(quiz__in=Quiz.objects.visible()).count()})


class ScoresView(ContentView):
    def results(self, user):
        scores = Score.objects.shown().filter(user=user).select_related("quiz").prefetch_related("quiz__questions")
        return ScoreSerializer(scores, many=True, context=self.context).data


class MyScoresView(ScoresView, MemberView):
    def get(self, request):
        points = points_of(request.user)
        mine = Score.objects.ranking().filter(user=request.user).exists()
        ahead = Score.objects.ranking().filter(points__gt=points).count()
        return Response(
            {"items": self.results(request.user), "points": points, "place": ahead + 1 if mine else None}
        )

    def delete(self, request):
        request.user.scores.all().delete()
        return Response(status=204)


class MemberScoresView(ScoresView, PublicView):
    """The results on a public profile, when its owner agreed to show them."""

    def get(self, request, username):
        if "\0" in username:
            raise NotFound
        members = Member.objects.select_related("user").filter(public=True, ranked=True, user__is_active=True)
        user = get_object_or_404(members, user__username__iexact=username).user
        return Response({"items": self.results(user), "points": points_of(user)})
