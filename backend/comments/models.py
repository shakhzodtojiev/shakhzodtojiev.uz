from django.contrib.auth.models import User
from django.db import models, transaction

from portfolio.models import Post


class CommentQuerySet(models.QuerySet):
    def shown(self):
        """A blocked member's comments are hidden too, and return once they are unblocked."""
        return self.filter(hidden=False, user__is_active=True).exclude(text="")

    def listed(self):
        """What the admin panel lists: the empty place of a comment deleted by its author isn't shown there."""
        return self.exclude(text="").exclude(user=None)

    def threads(self):
        """Top-level comments. A deleted comment keeps its place only when it has replies."""
        roots = self.filter(parent=None)
        answered = Comment.objects.shown().filter(parent=models.OuterRef("pk"))
        return roots.filter(models.Q(pk__in=roots.shown()) | models.Exists(answered))


class Comment(models.Model):
    """A comment under an article or a community topic. A reply is a comment with a `parent`. Replies can't be replied to."""

    LIMIT = 2000
    # So that one page doesn't grow without end.
    REPLIES = 50

    # The database itself cascades, so articles and accounts can still be deleted after a rollback.
    post = models.ForeignKey(Post, models.DB_CASCADE, related_name="comments", verbose_name="maqola yoki mavzu")
    # Deleting an account deletes its comments, other people's replies stay: see signals.py.
    user = models.ForeignKey(User, models.DB_CASCADE, null=True, related_name="comments", verbose_name="kim yozgan")
    parent = models.ForeignKey("self", models.DB_CASCADE, null=True, related_name="replies", verbose_name="qaysi izohga")
    # Empty text: the comment was deleted, but others replied to it, so its place remains.
    text = models.TextField("izoh", max_length=LIMIT, blank=True)
    hidden = models.BooleanField(
        "yashirilgan", default=False, help_text="Belgi qo'yilsa, izoh saytda ko'rinmaydi, lekin shu yerda qoladi."
    )
    reviewed = models.BooleanField(
        "ko'rilgan",
        default=False,
        # Comments can still be written after a rollback to an older version.
        db_default=False,
        help_text="Faqat admin uchun belgi: yangi izohlarni eskisidan ajratadi.",
    )
    created_at = models.DateTimeField("yozilgan", auto_now_add=True)
    edited_at = models.DateTimeField("tahrirlangan", null=True, editable=False)

    objects = CommentQuerySet.as_manager()

    class Meta:
        verbose_name = "izoh"
        verbose_name_plural = "izohlar"
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.text[:60] or "O'chirilgan izoh"

    @property
    def shown(self):
        return bool(self.text and self.user and self.user.is_active and not self.hidden)

    @classmethod
    def lock(cls, **match):
        """When a reply and a deletion happen at once, the second waits for the first."""
        return cls.objects.select_for_update(of=["self"]).filter(**match).first()

    @transaction.atomic
    def remove(self):
        """The text is always deleted for good. The replies under it stay."""
        if Comment.lock(pk=self.pk) is None:
            return
        if self.replies.exists():
            Comment.objects.filter(pk=self.pk).update(text="", user=None)
        else:
            self.delete()
