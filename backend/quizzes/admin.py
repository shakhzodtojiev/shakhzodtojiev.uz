from django.contrib import admin
from django.db.models import Count

from portfolio.admin import PreviewMixin, hide, publish

from .models import Question, Quiz, Score


class QuestionInline(admin.StackedInline):
    model = Question
    extra = 1
    fieldsets = [
        (None, {"fields": ["text_uz", "options_uz", "explanation_uz", "position"]}),
        ("Inglizcha", {"classes": ["collapse"], "fields": ["text_en", "options_en", "explanation_en"]}),
    ]

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        field = super().formfield_for_dbfield(db_field, request, **kwargs)
        if db_field.name.startswith(("text_", "options_", "explanation_")):
            field.widget.attrs["rows"] = 5 if db_field.name.startswith("options_") else 3
        return field


@admin.register(Quiz)
class QuizAdmin(PreviewMixin, admin.ModelAdmin):
    list_display = ["title_uz", "question_count", "published_at", "published"]
    list_editable = ["published"]
    list_filter = ["published", "topics"]
    search_fields = ["title_uz", "title_en", "questions__text_uz"]
    filter_horizontal = ["topics"]
    readonly_fields = ["preview"]
    actions = [publish, hide]
    inlines = [QuestionInline]
    fieldsets = [
        (None, {"fields": ["published", "preview", "title_uz", "summary_uz", "topics"]}),
        ("Inglizcha", {"classes": ["collapse"], "fields": ["title_en", "summary_en"]}),
        ("Vaqt va manzil", {"classes": ["collapse"], "fields": ["published_at", "slug"]}),
    ]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(count=Count("questions", distinct=True))

    @admin.display(description="Savollar", ordering="count")
    def question_count(self, quiz):
        return quiz.count


@admin.register(Score)
class ScoreAdmin(admin.ModelAdmin):
    """Read only: a result comes only from taking the quiz. It can be deleted."""

    list_display = ["user", "quiz", "first", "best", "total", "tries", "last_at"]
    list_filter = ["quiz"]
    list_select_related = ["user", "quiz"]
    search_fields = ["user__username", "user__member__name", "quiz__title_uz"]
    date_hierarchy = "last_at"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
