from django.conf import settings
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import AdminUserCreationForm
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils.html import format_html

from .models import Identity, Member, Session


class MemberInline(admin.StackedInline):
    model = Member
    can_delete = False
    verbose_name_plural = "profil"
    fieldsets = [
        (None, {"fields": ["name", "avatar", "work", "city", "about", "public"]}),
        ("Havolalar", {"fields": ["website", "telegram", "github"]}),
    ]


class LookInline(admin.TabularInline):
    """Faqat ko'rish uchun: odam bu ro'yxatni shu payt o'zi ham o'zgartirayotgan bo'lishi mumkin."""

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class SessionInline(LookInline):
    model = Session
    extra = 0
    fields = readonly_fields = ["device", "created_at", "seen_at"]
    verbose_name_plural = "saytga kirgan qurilmalar (chiqarish: ro'yxatdagi “Hamma qurilmadan chiqarish” amali)"


class IdentityInline(LookInline):
    model = Identity
    extra = 0
    fields = readonly_fields = ["provider", "label", "created_at"]
    verbose_name_plural = "ulangan kirish usullari"


class NewUserForm(AdminUserCreationForm):
    class Meta(AdminUserCreationForm.Meta):
        fields = ["username", "email"]


admin.site.unregister(User)


@admin.register(User)
class MemberAdmin(UserAdmin):
    """Foydalanuvchini qidirish, tahrirlash, bloklash, parolini yangilash va o'chirish bitta joyda."""

    list_display = ["photo", "username", "profile_name", "email", "role", "is_active", "shown", "date_joined", "seen"]
    list_display_links = ["photo", "username"]
    list_filter = ["is_active", "is_staff", "member__public", "date_joined"]
    list_select_related = ["member"]
    list_per_page = 50
    search_fields = ["username", "email", "member__name", "member__telegram", "member__github"]
    ordering = ["-date_joined"]
    date_hierarchy = "date_joined"
    actions = ["block", "unblock", "hide_profile", "show_profile", "drop_avatar", "sign_out"]
    inlines = [MemberInline, IdentityInline, SessionInline]
    readonly_fields = ["open_profile", "open_comments", "last_login", "date_joined"]
    add_form = NewUserForm
    add_fieldsets = [(None, {"classes": ["wide"], "fields": ["username", "email", "password1", "password2"]})]
    fieldsets = [
        (None, {"fields": ["username", "email", "password", "is_active", "open_profile", "open_comments"]}),
        (
            "Admin huquqlari",
            {"classes": ["collapse"], "fields": ["is_staff", "is_superuser", "groups", "user_permissions"]},
        ),
        ("Sanalar", {"classes": ["collapse"], "fields": ["date_joined", "last_login"]}),
    ]

    def get_inlines(self, request, obj):
        # Yangi hisobga profil o'zi ochiladi, uni keyingi sahifada to'ldirish mumkin.
        return super().get_inlines(request, obj) if obj else []

    @admin.display(description="")
    def photo(self, user):
        if not user.member.avatar:
            return "—"
        style = "border-radius:6px;display:block"
        url = reverse("media", args=[user.member.avatar.name])
        return format_html('<img src="{}" width="36" height="36" alt="" style="{}">', url, style)

    @admin.display(description="ism", ordering="member__name")
    def profile_name(self, user):
        return user.member.name

    @admin.display(description="huquqi", ordering="is_superuser")
    def role(self, user):
        return "Admin" if user.is_superuser else "Xodim" if user.is_staff else "Foydalanuvchi"

    @admin.display(description="profili ochiq", boolean=True, ordering="member__public")
    def shown(self, user):
        return user.member.public

    @admin.display(description="oxirgi marta kirgan", ordering="member__seen_at")
    def seen(self, user):
        return user.member.seen_at

    @admin.display(description="Saytdagi profili")
    def open_profile(self, user):
        if not (user.pk and user.is_active and user.member.public):
            return "Hammadan yashirin."
        url = f"{settings.SITE_URL}/profil/{user.username}"
        return format_html('<a href="{}" target="_blank">{}</a>', url, url)

    @admin.display(description="Izohlari")
    def open_comments(self, user):
        count = user.comments.count()
        if not count:
            return "Hali yozmagan."
        url = reverse("admin:comments_comment_changelist")
        return format_html('<a href="{}?user__id__exact={}">{} ta izoh</a>', url, user.pk, count)

    def others(self, request, users):
        """O'zini yoki boshqa adminni ro'yxatdan bir bosishda bloklab qo'yib bo'lmaydi."""
        return users.filter(is_staff=False).exclude(pk=request.user.pk)

    @admin.action(description="Bloklash va saytdan chiqarish", permissions=["change"])
    def block(self, request, users):
        chosen = list(self.others(request, users).values_list("pk", flat=True))
        Session.objects.filter(user__in=chosen).delete()
        count = User.objects.filter(pk__in=chosen).update(is_active=False)
        self.message_user(request, f"{count} ta hisob bloklandi. Adminlar bu yerdan bloklanmaydi.")

    @admin.action(description="Blokdan chiqarish", permissions=["change"])
    def unblock(self, request, users):
        self.message_user(request, f"{users.update(is_active=True)} ta hisob ochildi.")

    @admin.action(description="Profilini yashirish", permissions=["change"])
    def hide_profile(self, request, users):
        count = Member.objects.filter(user__in=users).update(public=False)
        self.message_user(request, f"{count} ta profil yashirildi.")

    @admin.action(description="Profilini ko'rsatish", permissions=["change"])
    def show_profile(self, request, users):
        count = Member.objects.filter(user__in=users).update(public=True)
        self.message_user(request, f"{count} ta profil ochildi.")

    @admin.action(description="Rasmini olib tashlash", permissions=["change"])
    def drop_avatar(self, request, users):
        members = Member.objects.filter(user__in=users).exclude(avatar="")
        for member in members:
            member.avatar = ""
            member.save(update_fields=["avatar"])
        self.message_user(request, f"{len(members)} ta rasm olib tashlandi.")

    @admin.action(description="Hamma qurilmadan chiqarish", permissions=["change"])
    def sign_out(self, request, users):
        count, _ = Session.objects.filter(user__in=users).delete()
        self.message_user(request, f"{count} ta qurilmadan chiqarildi.")

    def has_delete_permission(self, request, obj=None):
        """Admin o'z hisobini o'chirib qo'yolmaydi, ro'yxatdan belgilasa ham."""
        return obj != request.user and super().has_delete_permission(request, obj)
