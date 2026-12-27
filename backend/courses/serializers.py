from django.db.models import Count
from rest_framework import serializers

from portfolio.models import Post
from portfolio.serializers import TopicSerializer, TranslatedField
from quizzes.models import Quiz

from .models import Course, Lesson


class EntrySerializer(serializers.Serializer):
    """Enough for a link to an article, a quiz or a course."""

    slug = serializers.CharField()
    title = TranslatedField()
    # Without a translated title the link is Uzbek, and the page marks its language.
    lang = serializers.SerializerMethodField()

    def get_lang(self, entry):
        return "en" if self.context["lang"] == "en" and entry.title_en else "uz"


class CourseSerializer(EntrySerializer, serializers.ModelSerializer):
    summary = TranslatedField()
    topics = TopicSerializer(many=True)
    lessons = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = ["slug", "title", "summary", "topics", "lessons", "lang", "published_at"]

    def get_lessons(self, course):
        return course.lesson_count


class LessonSerializer(EntrySerializer):
    summary = TranslatedField()
    minutes = serializers.SerializerMethodField()

    def get_minutes(self, post):
        return post.minutes(self.context["lang"])


def link(entry, context):
    return EntrySerializer(entry, context=context).data if entry else None


def open_quizzes(course):
    """Quizzes of this course that visitors can open, by id."""
    ids = [course.quiz_id, *course.lessons.values_list("quiz_id", flat=True)]
    return Quiz.objects.visible().in_bulk([pk for pk in ids if pk])


def full_course(course, context, draft=False):
    """A draft shows every lesson, so the owner sees the whole order before anything is out."""
    lessons = (course.lessons if draft else course.lessons.visible()).select_related("post")
    # Counting drops the usual order, so it is asked for again.
    lessons = lessons.annotate(labs=Count("post__labs")).order_by("position", "id")
    lessons, quizzes = list(lessons), open_quizzes(course)
    shown = set(Post.objects.visible().filter(lesson__course=course).values_list("pk", flat=True))
    course.lesson_count = len(lessons)
    return {
        **CourseSerializer(course, context=context).data,
        "lessons": [
            {
                **LessonSerializer(lesson.post, context=context).data,
                "draft": lesson.post_id not in shown,
                "quiz": link(quizzes.get(lesson.quiz_id), context),
                "labs": lesson.labs,
            }
            for lesson in lessons
        ],
        "quiz": link(quizzes.get(course.quiz_id), context),
        "draft": draft,
    }


def place(context, **entry):
    """Where an article or a quiz stands in its course: place(context, post=post) or place(context, quiz=quiz)."""
    found = Lesson.objects.visible().filter(course__in=Course.objects.visible(), **entry)
    lesson = found.select_related("course").first()
    if lesson is None:
        return None
    course, quizzes = lesson.course, open_quizzes(lesson.course)
    lessons = list(course.lessons.visible().select_related("post"))
    number = lessons.index(lesson)
    before, after = lessons[:number], lessons[number + 1 :]
    return {
        "course": link(course, context),
        "number": number + 1,
        "total": len(lessons),
        "article": link(lesson.post, context),
        "previous": link(before[-1].post, context) if before else None,
        "next": link(after[0].post, context) if after else None,
        "quiz": link(quizzes.get(lesson.quiz_id), context),
        # Offered after the last lesson only.
        "final": None if after else link(quizzes.get(course.quiz_id), context),
    }
