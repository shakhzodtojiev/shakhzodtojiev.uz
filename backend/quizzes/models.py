from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.db.models.functions import Greatest, Least
from django.utils import timezone

from portfolio.models import Entry, EntryQuerySet

MARK = "*"


def lines(text):
    return [line.strip() for line in text.splitlines() if line.strip()]


class QuizQuerySet(EntryQuerySet):
    def visible(self):
        """A quiz without questions doesn't show, even when it is marked as published."""
        return super().visible().filter(models.Exists(Question.objects.filter(quiz=models.OuterRef("pk"))))


class Quiz(Entry):
    PREVIEW = "preview-quiz"

    objects = QuizQuerySet.as_manager()

    class Meta:
        verbose_name = "test"
        verbose_name_plural = "testlar"
        ordering = ["-published_at", "-id"]

    @property
    def fallback_slug(self):
        return "quiz"

    @property
    def path(self):
        return f"/quizzes/{self.slug}"


class Question(models.Model):
    """One question with one right answer. The answers are typed one per line, the right one starts with a star."""

    LEAST, MOST = 2, 8

    quiz = models.ForeignKey(Quiz, models.DB_CASCADE, related_name="questions", verbose_name="test")
    position = models.PositiveSmallIntegerField("tartib", default=0, help_text="Kichik raqam oldin chiqadi.")
    text_uz = models.TextField("savol", max_length=2000, help_text="Markdown ishlaydi: **qalin**, `kod`, ``` kod ```")
    text_en = models.TextField("savol (inglizcha)", max_length=2000, blank=True)
    options_uz = models.TextField(
        "javoblar",
        max_length=2000,
        help_text="Har qatorga bitta javob yozing, to'g'risining boshiga * qo'ying.",
    )
    options_en = models.TextField(
        "javoblar (inglizcha)",
        max_length=2000,
        blank=True,
        help_text="O'zbekchasi bilan bir xil tartibda, * shart emas.",
    )
    explanation_uz = models.TextField(
        "tushuntirish", max_length=1000, blank=True, help_text="Test topshirilgandan keyin savol ostida chiqadi."
    )
    explanation_en = models.TextField("tushuntirish (inglizcha)", max_length=1000, blank=True)

    class Meta:
        verbose_name = "savol"
        verbose_name_plural = "savollar"
        ordering = ["position", "id"]

    def __str__(self):
        return self.text_uz[:60]

    def clean(self):
        errors = {}
        given = lines(self.options_uz)
        bare = [line.removeprefix(MARK).strip() for line in given]
        if not self.LEAST <= len(given) <= self.MOST:
            errors["options_uz"] = f"{self.LEAST} tadan {self.MOST} tagacha javob yozing, har birini alohida qatorga."
        elif sum(line.startswith(MARK) for line in given) != 1:
            errors["options_uz"] = "Bitta to'g'ri javobning boshiga * qo'ying."
        elif not all(bare):
            errors["options_uz"] = "* dan keyin javobning o'zini ham yozing."
        elif len(set(bare)) != len(bare):
            errors["options_uz"] = "Bir xil javob ikki marta yozilgan."
        if self.options_en and len(lines(self.options_en)) != len(given):
            errors["options_en"] = "Inglizcha javoblar soni o'zbekchasi bilan bir xil bo'lsin."
        if bool(self.text_en) != bool(self.options_en):
            errors.setdefault("options_en", "Savol va javoblarning inglizchasini birga yozing.")
        if self.text_en and self.explanation_uz and not self.explanation_en:
            errors["explanation_en"] = "Tushuntirishning inglizchasini ham yozing."
        if errors:
            raise ValidationError(errors)

    def options(self, lang):
        """The answers without the star, so the page never shows which one is right."""
        text = (self.options_en if lang == "en" else "") or self.options_uz
        return [line.removeprefix(MARK).strip() for line in lines(text)]

    @property
    def correct(self):
        """Position of the right answer, counted from zero."""
        return next(number for number, line in enumerate(lines(self.options_uz)) if line.startswith(MARK))


class ScoreQuerySet(models.QuerySet):
    def shown(self):
        """Scores of quizzes that visitors can open."""
        return self.filter(quiz__in=Quiz.objects.visible())

    def ranking(self):
        """One row for each member who agreed to be in the ranking: the most points first, then who got there earlier."""
        return (
            self.shown()
            .filter(user__is_active=True, user__is_staff=False, user__member__ranked=True)
            .values("user")
            .annotate(points=models.Sum("first"), quizzes=models.Count("pk"), last=models.Max("first_at"))
            .order_by("-points", "last", "user")
        )


class Score(models.Model):
    """A member's result in one quiz. The answers themselves are never stored.

    The right answers show after the first try, so only the first one counts in the ranking.
    """

    user = models.ForeignKey(settings.AUTH_USER_MODEL, models.DB_CASCADE, related_name="scores", verbose_name="foydalanuvchi")
    quiz = models.ForeignKey(Quiz, models.DB_CASCADE, related_name="scores", verbose_name="test")
    first = models.PositiveSmallIntegerField("birinchi urinish")
    best = models.PositiveSmallIntegerField("eng yaxshi natija")
    total = models.PositiveSmallIntegerField("savollar")
    tries = models.PositiveIntegerField("urinishlar", default=1)
    first_at = models.DateTimeField("birinchi marta yechgan", default=timezone.now)
    last_at = models.DateTimeField("oxirgi marta yechgan", default=timezone.now)

    objects = ScoreQuerySet.as_manager()

    class Meta:
        verbose_name = "test natijasi"
        verbose_name_plural = "test natijalari"
        ordering = ["-last_at"]
        constraints = [models.UniqueConstraint(fields=["user", "quiz"], name="score_once_per_quiz")]

    def __str__(self):
        return f"{self.user}, {self.quiz}: {self.best}/{self.total}"

    @classmethod
    def record(cls, user, quiz, points, total):
        """Returns whether this was the first try."""
        start = {"first": points, "best": points, "total": total}
        with transaction.atomic():
            score, created = cls.objects.get_or_create(user=user, quiz=quiz, defaults=start)
            if not created:
                # A changed number of questions makes the old best result meaningless.
                best = Greatest("best", points) if score.total == total else points
                changes = {"best": best, "total": total, "tries": models.F("tries") + 1, "last_at": timezone.now()}
                if score.total != total:
                    changes["first"] = Least("first", total)
                cls.objects.filter(pk=score.pk).update(**changes)
        return created
