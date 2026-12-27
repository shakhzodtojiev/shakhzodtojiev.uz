from django.core.exceptions import ValidationError
from django.db import models

from portfolio.models import Post


class Lab(models.Model):
    """A Rust exercise under an article. The visitor's browser sends the code to the Rust Playground, never here."""

    ARROW = " => "

    post = models.ForeignKey(
        Post,
        models.DB_CASCADE,
        related_name="labs",
        limit_choices_to={"kind": Post.Kind.ARTICLE},
        verbose_name="maqola",
    )
    position = models.PositiveSmallIntegerField("tartib", default=0, help_text="Kichik raqam oldin chiqadi.")
    title_uz = models.CharField("sarlavha", max_length=140)
    title_en = models.CharField("sarlavha (inglizcha)", max_length=140, blank=True)
    text_uz = models.TextField("vazifa", max_length=2000, help_text="Markdown ishlaydi. Nima qilish kerakligini yozing.")
    text_en = models.TextField("vazifa (inglizcha)", max_length=2000, blank=True)
    code = models.TextField("boshlang'ich kod", max_length=4000, help_text="O'quvchi shu koddan boshlaydi.")
    checks = models.TextField(
        "tekshiruvlar",
        max_length=2000,
        blank=True,
        help_text='Har qatorda bitta: ifoda => kutilgan javob. Masalan: double(4) => 8 yoki greet("Ali") => "Salom, Ali!"',
    )
    output = models.TextField(
        "kutilgan natija",
        max_length=2000,
        blank=True,
        help_text="Dastur ekranga aynan nima chiqarishi kerak. Tekshiruv yozgan bo'lsangiz, bo'sh qoldiring.",
    )
    hint_uz = models.TextField("yordam", max_length=600, blank=True)
    hint_en = models.TextField("yordam (inglizcha)", max_length=600, blank=True)
    solution = models.TextField("yechim", max_length=4000, help_text="O'quvchi so'raganda ochiladi.")

    class Meta:
        verbose_name = "mashq"
        verbose_name_plural = "mashqlar"
        ordering = ["position", "id"]

    def __str__(self):
        return self.title_uz

    def clean(self):
        if bool(self.checks.strip()) == bool(self.output.strip()):
            raise ValidationError("Tekshiruvlar yoki kutilgan natijadan aynan bittasini to'ldiring.")
        for line in filter(str.strip, self.checks.splitlines()):
            call, arrow, answer = line.partition(self.ARROW)
            if not (call.strip() and arrow and answer.strip()):
                raise ValidationError({"checks": f"Bu qator \"ifoda => javob\" ko'rinishida emas: {line}"})
        if self.title_en and not self.text_en:
            raise ValidationError({"text_en": "Vazifaning inglizchasini ham yozing."})

    @property
    def check_list(self):
        """[["double(4)", "8"], ...]"""
        lines = filter(str.strip, self.checks.splitlines())
        return [[part.strip() for part in line.split(self.ARROW, 1)] for line in lines]
