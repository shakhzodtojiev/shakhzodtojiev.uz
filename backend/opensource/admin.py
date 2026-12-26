from django.contrib import admin

from portfolio.admin import PreviewMixin, hide, publish

from .models import Program


@admin.register(Program)
class ProgramAdmin(PreviewMixin, admin.ModelAdmin):
    list_display = ["title_uz", "replaces", "tested_version", "published_at", "published"]
    list_editable = ["published"]
    list_filter = ["published", "topics"]
    search_fields = ["title_uz", "title_en", "replaces", "body_uz"]
    filter_horizontal = ["topics"]
    autocomplete_fields = ["quiz"]
    readonly_fields = ["preview"]
    actions = [publish, hide]
    fieldsets = [
        (None, {"fields": ["published", "preview", "title_uz", "summary_uz", "replaces", "body_uz", "cover", "topics"]}),
        ("O'rnatish", {"fields": ["install_uz", "tested_version", "tested_at"]}),
        ("Test va video", {"fields": ["quiz", "video_url"]}),
        ("Muallif", {"classes": ["collapse"], "fields": ["author_name", "author_github"]}),
        ("Dastur haqida", {"fields": ["license", "site_url", "repo_url"]}),
        ("Inglizcha", {"classes": ["collapse"], "fields": ["title_en", "summary_en", "body_en", "install_en"]}),
        ("Vaqt va manzil", {"classes": ["collapse"], "fields": ["published_at", "slug"]}),
    ]
