from django.contrib import admin
from django.db.models import Count

from portfolio.admin import PreviewMixin, hide, publish

from .models import Course, Lesson


class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 1
    fields = ["position", "post", "quiz"]
    autocomplete_fields = ["post", "quiz"]


@admin.register(Course)
class CourseAdmin(PreviewMixin, admin.ModelAdmin):
    list_display = ["title_uz", "lesson_count", "published_at", "published"]
    list_editable = ["published"]
    list_filter = ["published", "topics"]
    search_fields = ["title_uz", "title_en"]
    filter_horizontal = ["topics"]
    autocomplete_fields = ["quiz"]
    readonly_fields = ["preview"]
    actions = [publish, hide]
    inlines = [LessonInline]
    fieldsets = [
        (None, {"fields": ["published", "preview", "title_uz", "summary_uz", "topics", "quiz"]}),
        ("Inglizcha", {"classes": ["collapse"], "fields": ["title_en", "summary_en"]}),
        ("Vaqt va manzil", {"classes": ["collapse"], "fields": ["published_at", "slug"]}),
    ]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(count=Count("lessons", distinct=True))

    @admin.display(description="Darslar", ordering="count")
    def lesson_count(self, course):
        return course.count
