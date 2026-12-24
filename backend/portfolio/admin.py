from django.conf import settings
from django.contrib import admin
from django.utils.html import format_html

from .models import Image, Link, Message, Post, Profile, Project, Topic

SECTIONS = {Post.Kind.ARTICLE: "maqolalar", Post.Kind.NEWS: "yangiliklar"}


@admin.action(description="Saytda ko'rsatish")
def publish(modeladmin, request, queryset):
    queryset.update(published=True)


@admin.action(description="Saytdan yashirish")
def hide(modeladmin, request, queryset):
    queryset.update(published=False)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    fieldsets = [
        (None, {"fields": ["name", "cover", "headline_uz", "title_uz", "intro_uz", "about_uz"]}),
        ("Inglizcha", {"fields": ["headline_en", "title_en", "intro_en", "about_en"]}),
    ]

    def has_add_permission(self, request):
        return not Profile.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Link)
class LinkAdmin(admin.ModelAdmin):
    list_display = ["label", "url", "position"]
    list_editable = ["position"]


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ["name_uz", "name_en", "slug", "position"]
    list_editable = ["position"]
    prepopulated_fields = {"slug": ["name_uz"]}


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ["name", "status", "position", "published"]
    list_editable = ["status", "position", "published"]
    list_filter = ["published", "status", "topics"]
    search_fields = ["name", "summary_uz"]
    filter_horizontal = ["topics"]
    actions = [publish, hide]
    fieldsets = [
        (None, {"fields": ["published", "name", "summary_uz", "description_uz", "cover", "topics", "stack"]}),
        ("Havolalar va holat", {"fields": ["status", "live_url", "repo_url", "position"]}),
        ("Inglizcha", {"classes": ["collapse"], "fields": ["summary_en", "description_en"]}),
    ]


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ["title_uz", "kind", "published_at", "published"]
    list_editable = ["published"]
    list_filter = ["kind", "published", "topics"]
    search_fields = ["title_uz", "title_en", "body_uz"]
    filter_horizontal = ["topics"]
    readonly_fields = ["preview"]
    actions = [publish, hide]
    fieldsets = [
        (
            None,
            {
                "fields": [
                    *["published", "preview", "kind", "title_uz", "summary_uz"],
                    *["body_uz", "cover", "topics", "comments_open"],
                ]
            },
        ),
        ("Inglizcha", {"classes": ["collapse"], "fields": ["title_en", "summary_en", "body_en"]}),
        ("Vaqt va manzil", {"classes": ["collapse"], "fields": ["published_at", "slug"]}),
    ]

    @admin.display(description="Ko'rib chiqish")
    def preview(self, post):
        if not post.pk:
            return "Avval saqlang, keyin shu yerda havola chiqadi."
        url = f"{settings.SITE_URL}/{SECTIONS[post.kind]}/{post.slug}?preview={post.preview_token()}"
        return format_html('<a href="{}" target="_blank">Saytda qanday ko\'rinishini ochish</a>', url)


@admin.register(Image)
class ImageAdmin(admin.ModelAdmin):
    list_display = ["title", "code", "created_at"]
    readonly_fields = ["code"]
    fields = ["title", "cover", "code"]

    @admin.display(description="Maqolaga qo'yiladigan yozuv")
    def code(self, image):
        return format_html("<code>{}</code>", image.markdown) if image.pk else "Saqlagandan keyin chiqadi."


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ["name", "contact", "created_at", "is_read"]
    list_editable = ["is_read"]
    list_filter = ["is_read"]
    readonly_fields = ["name", "contact", "text", "created_at"]

    def has_add_permission(self, request):
        return False
