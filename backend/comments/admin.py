from django.conf import settings
from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from .models import Comment


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """Izohlarni ko'rish, yashirish va o'chirish. Birovning so'zi bu yerdan o'zgartirilmaydi."""

    list_display = ["short", "writer", "post", "created_at", "reviewed", "hidden"]
    list_editable = ["reviewed", "hidden"]
    list_filter = ["reviewed", "hidden", "created_at"]
    list_select_related = ["post", "user__member"]
    list_per_page = 50
    search_fields = ["text", "user__username", "user__member__name", "post__title_uz"]
    date_hierarchy = "created_at"
    actions = ["review", "hide", "show"]
    fields = ["text", "reviewed", "hidden", "writer", "post", "parent", "created_at", "edited_at", "open_page"]
    readonly_fields = ["text", "writer", "post", "parent", "created_at", "edited_at", "open_page"]

    def get_queryset(self, request):
        return super().get_queryset(request).listed()

    def has_add_permission(self, request):
        return False

    def delete_model(self, request, comment):
        """Saytdagidek: boshqalarning javobi o'chib ketmaydi."""
        comment.remove()

    def delete_queryset(self, request, comments):
        for comment in comments:
            comment.remove()

    @admin.display(description="izoh", ordering="text")
    def short(self, comment):
        return comment.text if len(comment.text) <= 120 else f"{comment.text[:120]}…"

    @admin.display(description="kim yozgan", ordering="user__username")
    def writer(self, comment):
        user = comment.user
        url = reverse("admin:auth_user_change", args=[user.pk])
        state = "" if user.is_active else ", bloklangan"
        return format_html('<a href="{}">{} ({}{})</a>', url, user.member.name, user.username, state)

    @admin.display(description="Saytda")
    def open_page(self, comment):
        if not comment.shown:
            return "Hammadan yashirin."
        url = f"{settings.SITE_URL}/maqolalar/{comment.post.slug}?izoh={comment.pk}#izoh-{comment.pk}"
        return format_html('<a href="{}" target="_blank">Maqola tagida ochish</a>', url)

    @admin.action(description="Ko'rilgan deb belgilash", permissions=["change"])
    def review(self, request, comments):
        self.message_user(request, f"{comments.update(reviewed=True)} ta izoh ko'rilgan deb belgilandi.")

    @admin.action(description="Saytdan yashirish", permissions=["change"])
    def hide(self, request, comments):
        self.message_user(request, f"{comments.update(hidden=True, reviewed=True)} ta izoh yashirildi.")

    @admin.action(description="Saytda ko'rsatish", permissions=["change"])
    def show(self, request, comments):
        self.message_user(request, f"{comments.update(hidden=False)} ta izoh ochildi.")
