from django.contrib.auth.models import User
from django.db import models, transaction

from portfolio.models import Post


class CommentQuerySet(models.QuerySet):
    def shown(self):
        """Bloklangan odamning izohlari ham ko'rinmaydi, blokdan chiqsa qaytadi."""
        return self.filter(hidden=False, user__is_active=True).exclude(text="")

    def listed(self):
        """Admin panelda turadiganlari: egasi o'chirgan izohning bo'sh o'rni u yerga chiqmaydi."""
        return self.exclude(text="").exclude(user=None)

    def threads(self):
        """Bosh izohlar. O'chirilgan izohning o'rni faqat tagida javob bo'lsa qoladi."""
        roots = self.filter(parent=None)
        answered = Comment.objects.shown().filter(parent=models.OuterRef("pk"))
        return roots.filter(models.Q(pk__in=roots.shown()) | models.Exists(answered))


class Comment(models.Model):
    """Maqola tagidagi izoh. Javob ham izoh, faqat `parent` bilan. Javobga javob yozilmaydi."""

    LIMIT = 2000
    # Bitta sahifa cheksiz o'sib ketmasligi uchun.
    REPLIES = 50

    # O'chirishni bazaning o'zi bajaradi: sayt oldingi versiyaga qaytarilsa ham maqola va hisoblar o'chaveradi.
    post = models.ForeignKey(Post, models.DB_CASCADE, related_name="comments", verbose_name="maqola")
    # Hisob o'chirilsa, uning izohlari ham o'chadi, boshqalarning javobi esa qoladi: signals.py.
    user = models.ForeignKey(User, models.DB_CASCADE, null=True, related_name="comments", verbose_name="kim yozgan")
    parent = models.ForeignKey("self", models.DB_CASCADE, null=True, related_name="replies", verbose_name="qaysi izohga")
    # Bo'sh matn: izoh o'chirilgan, lekin tagida boshqalarning javobi bor, shuning uchun o'rni qolgan.
    text = models.TextField("izoh", max_length=LIMIT, blank=True)
    hidden = models.BooleanField(
        "yashirilgan", default=False, help_text="Belgi qo'yilsa, izoh saytda ko'rinmaydi, lekin shu yerda qoladi."
    )
    reviewed = models.BooleanField(
        "ko'rilgan",
        default=False,
        # Oldingi versiyaga qaytilsa ham izoh yozilaveradi.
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
        """Javob yozish va izohni o'chirish bir vaqtga to'g'ri kelsa, ikkinchisi birinchisini kutadi."""
        return cls.objects.select_for_update(of=["self"]).filter(**match).first()

    @transaction.atomic
    def remove(self):
        """Matn har doim butunlay o'chadi. Tagidagi javoblar esa qoladi."""
        if Comment.lock(pk=self.pk) is None:
            return
        if self.replies.exists():
            Comment.objects.filter(pk=self.pk).update(text="", user=None)
        else:
            self.delete()
