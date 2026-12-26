from django.contrib import admin
from django.utils.html import format_html

from .models import Task


@admin.action(description="Kerak emas deb belgilash")
def skip(modeladmin, request, queryset):
    queryset.update(state=Task.State.SKIPPED)


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ["__str__", "project", "kind", "state", "open", "link"]
    list_filter = ["state", "open", "kind"]
    search_fields = ["title_uz", "title_en", "found_title", "project", "url"]
    readonly_fields = ["found_title", "open", "checked_at"]
    actions = [skip]
    fieldsets = [
        (None, {"fields": ["state", "found_title", "url", "project", "kind", "title_uz", "text_uz", "easy", "position"]}),
        ("Inglizcha", {"fields": ["title_en", "text_en"]}),
        ("GitHub", {"classes": ["collapse"], "fields": ["open", "checked_at"]}),
    ]

    @admin.display(description="Manzil")
    def link(self, task):
        return format_html('<a href="{}" target="_blank" rel="noopener">Ochish</a>', task.url)
