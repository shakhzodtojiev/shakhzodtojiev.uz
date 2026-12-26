from django.db import models

from portfolio.models import Entry, EntryQuerySet, Post
from quizzes.models import Quiz


class CourseQuerySet(EntryQuerySet):
    def visible(self):
        """A course shows once one of its lessons is out, even when it was marked as published before that."""
        lessons = Lesson.objects.visible().filter(course=models.OuterRef("pk"))
        return super().visible().filter(models.Exists(lessons))


class Course(Entry):
    PREVIEW = "preview-course"

    quiz = models.ForeignKey(
        Quiz,
        models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
        verbose_name="yakuniy test",
        help_text="Oxirgi darsdan keyin taklif qilinadi. Hamma darslar chiqmaguncha bo'sh qoldiring.",
    )

    objects = CourseQuerySet.as_manager()

    class Meta:
        verbose_name = "kurs"
        verbose_name_plural = "kurslar"
        ordering = ["-published_at", "-id"]

    @property
    def fallback_slug(self):
        return "course"

    @property
    def path(self):
        return f"/lessons/{self.slug}"


class LessonQuerySet(models.QuerySet):
    def visible(self):
        return self.filter(post__in=Post.objects.visible())


class Lesson(models.Model):
    """An article's place in a course. The text itself stays an article, with its own address and comments."""

    course = models.ForeignKey(Course, models.CASCADE, related_name="lessons", verbose_name="kurs")
    position = models.PositiveSmallIntegerField("tartib", default=0, help_text="Kichik raqam oldin chiqadi.")
    post = models.OneToOneField(
        Post,
        models.CASCADE,
        related_name="lesson",
        limit_choices_to={"kind": Post.Kind.ARTICLE},
        verbose_name="maqola",
    )
    quiz = models.OneToOneField(
        Quiz, models.SET_NULL, null=True, blank=True, related_name="lesson", verbose_name="dars testi"
    )

    objects = LessonQuerySet.as_manager()

    class Meta:
        verbose_name = "dars"
        verbose_name_plural = "darslar"
        ordering = ["position", "id"]

    def __str__(self):
        return str(self.post)
