from django.contrib import admin

from .models import Lab


@admin.register(Lab)
class LabAdmin(admin.ModelAdmin):
    list_display = ["title_uz", "post", "position"]
    list_editable = ["position"]
    list_select_related = ["post"]
    search_fields = ["title_uz", "title_en", "post__title_uz"]
    autocomplete_fields = ["post"]
    ordering = ["post", "position"]
    fieldsets = [
        (None, {"fields": ["post", "position", "title_uz", "text_uz", "code", "checks", "output", "hint_uz", "solution"]}),
        ("Inglizcha", {"classes": ["collapse"], "fields": ["title_en", "text_en", "hint_en"]}),
    ]
