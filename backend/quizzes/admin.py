from django.contrib import admin
from django.db.models import Count

from portfolio.admin import PreviewMixin, hide, publish

from .models import Question, Quiz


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
