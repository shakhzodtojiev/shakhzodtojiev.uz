from django.contrib import admin

from .models import Link, Message, Profile, Project


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return not Profile.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Link)
class LinkAdmin(admin.ModelAdmin):
    list_display = ["label", "url", "position"]
    list_editable = ["position"]


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ["name", "status", "units", "position", "published"]
    list_editable = ["status", "units", "position", "published"]


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ["name", "contact", "created_at", "is_read"]
    list_editable = ["is_read"]
    list_filter = ["is_read"]
    readonly_fields = ["name", "contact", "text", "created_at"]

    def has_add_permission(self, request):
        return False
