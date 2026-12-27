from django.conf import settings
from django.core.paginator import Paginator
from django.db import connection
from django.db.models import Count, Max, OuterRef, Q, Subquery
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404
from django.views.static import serve
from rest_framework import generics
from rest_framework.exceptions import NotFound
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from comments.models import Comment
from contribute.models import Task
from contribute.serializers import TaskSerializer
from courses.models import Course
from courses.serializers import CourseSerializer, place
from labs.serializers import LabSerializer
from opensource.models import Program
from opensource.serializers import ProgramSerializer
from quizzes.models import Quiz
from quizzes.serializers import QuizSerializer

from .models import Link, Post, Profile, Project, Topic
from .serializers import (
    DiscussionSerializer,
    FullPostSerializer,
    LinkSerializer,
    MessageSerializer,
    PostSerializer,
    ProfileSerializer,
    ProjectSerializer,
    TopicSerializer,
)

PAGE_SIZE = 12


class ContentView(APIView):
    """Language and topic are read the same way in every request: ?lang=en&topic=cloud"""

    @property
    def context(self):
        return {"lang": "en" if self.request.query_params.get("lang") == "en" else "uz"}

    def by_topic(self, queryset):
        topic = self.request.query_params.get("topic")
        return queryset.filter(topics__slug=topic) if topic else queryset

    def posts(self, kind=None):
        posts = Post.objects.visible().prefetch_related("topics")
        return self.by_topic(posts.filter(kind=kind) if kind else posts)

    def discussions(self):
        """Community topics with the number of comments shown, the most recently active first."""
        shown = Comment.objects.shown().filter(post=OuterRef("pk")).order_by().values("post")
        return (
            self.posts(Post.Kind.DISCUSSION)
            .annotate(
                comment_count=Coalesce(Subquery(shown.annotate(value=Count("pk")).values("value")), 0),
                active_at=Coalesce(Subquery(shown.annotate(value=Max("created_at")).values("value")), "published_at"),
            )
            .order_by("-active_at", "-id")
        )

    def projects(self):
        return self.by_topic(Project.objects.filter(published=True))

    def quizzes(self):
        return self.by_topic(Quiz.objects.visible().prefetch_related("topics", "questions"))

    def courses(self):
        shown = Count("lessons", filter=Q(lessons__post__in=Post.objects.visible()), distinct=True)
        return self.by_topic(Course.objects.visible().annotate(lesson_count=shown).prefetch_related("topics"))

    def programs(self):
        return self.by_topic(Program.objects.visible().prefetch_related("topics"))

    def topic_data(self, topics):
        return TopicSerializer(topics, many=True, context=self.context).data

    def used_topics(self):
        """A topic with nothing under it doesn't become a button."""
        posts = Q(post__in=Post.objects.visible())
        projects = Q(project__in=Project.objects.filter(published=True))
        quizzes = Q(quiz__in=Quiz.objects.visible())
        courses = Q(course__in=Course.objects.visible())
        programs = Q(program__in=Program.objects.visible())
        return Topic.objects.filter(posts | projects | quizzes | courses | programs).distinct()


class SiteView(ContentView):
    """Everything the home page needs, in one request."""

    def get(self, request):
        profile = Profile.objects.first()
        if profile is None:
            raise NotFound("The profile hasn't been filled in yet.")

        def posts(kind, count):
            return PostSerializer(self.posts(kind)[:count], many=True, context=self.context).data

        tasks = Task.objects.visible()[:5]
        return Response(
            {
                "profile": ProfileSerializer(profile, context=self.context).data,
                "links": LinkSerializer(Link.objects.all(), many=True).data,
                "fields": self.topic_data(Topic.objects.all()),
                "topics": self.topic_data(self.used_topics()),
                "articles": posts(Post.Kind.ARTICLE, 5),
                "news": posts(Post.Kind.NEWS, 5),
                "discussions": DiscussionSerializer(self.discussions()[:5], many=True, context=self.context).data,
                "courses": CourseSerializer(self.courses()[:5], many=True, context=self.context).data,
                "programs": ProgramSerializer(self.programs()[:5], many=True, context=self.context).data,
                # Tasks have no topics, so a topic leaves none.
                "tasks": [] if request.query_params.get("topic") else TaskSerializer(tasks, many=True, context=self.context).data,
                "quizzes": QuizSerializer(self.quizzes()[:5], many=True, context=self.context).data,
                "projects": ProjectSerializer(self.projects(), many=True, context=self.context).data,
            }
        )


class PostListView(ContentView):
    def get(self, request):
        kind = request.query_params.get("kind")
        talk = kind == Post.Kind.DISCUSSION
        serializer = DiscussionSerializer if talk else PostSerializer
        page = Paginator(self.discussions() if talk else self.posts(kind), PAGE_SIZE).get_page(request.query_params.get("page"))
        topics = Topic.objects.filter(post__in=Post.objects.visible().filter(kind=kind)).distinct()
        return Response(
            {
                "items": serializer(page.object_list, many=True, context=self.context).data,
                "topics": self.topic_data(topics),
                "page": page.number,
                "pages": page.paginator.num_pages,
            }
        )


class PostView(ContentView):
    def get(self, request, slug):
        post = get_object_or_404(Post.objects.prefetch_related("topics"), slug=slug)
        visible = Post.objects.visible().filter(pk=post.pk).exists()
        if not visible and not post.opens_with(request.query_params.get("preview", "")):
            raise NotFound
        return Response(
            {
                **FullPostSerializer(post, context=self.context).data,
                "draft": not visible,
                "lesson": place(self.context, post=post),
                "labs": LabSerializer(post.labs, many=True, context=self.context).data,
            }
        )


class MessageCreateView(generics.CreateAPIView):
    serializer_class = MessageSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "messages"


class HealthView(APIView):
    def get(self, request):
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        return Response({"status": "ok"})


def media(request, name):
    """Picture names never repeat, so they are cached for a year."""
    response = serve(request, name, document_root=settings.MEDIA_ROOT)
    response["Cache-Control"] = "public, max-age=31536000, immutable"
    return response
