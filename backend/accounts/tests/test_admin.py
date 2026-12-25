from django.contrib.auth.models import User
from django.urls import reverse

from accounts.models import Member, Session

from .base import PASSWORD, ApiTest, picture

LIST = "admin:auth_user_changelist"


class AdminTests(ApiTest):
    def setUp(self):
        super().setUp()
        self.user, self.key = self.member("ali", email="ali@example.com")
        self.owner = User.objects.create_superuser("ega", "", PASSWORD)
        self.client.force_login(self.owner)

    def act(self, action, *users):
        data = {"action": action, "_selected_action": [user.pk for user in users]}
        response = self.client.post(reverse(LIST), data)
        self.assertEqual(response.status_code, 302)
        self.user.refresh_from_db()

    def form(self, user, **changes):
        profile = user.member
        data = {
            **{"username": user.username, "email": user.email, "is_active": "on"},
            **{"member-TOTAL_FORMS": 1, "member-INITIAL_FORMS": 1, "member-0-id": profile.pk, "member-0-user": user.pk},
            **{"member-0-name": profile.name, "member-0-public": "on"},
            **{"identities-TOTAL_FORMS": 0, "identities-INITIAL_FORMS": 0},
            **{"site_sessions-TOTAL_FORMS": 0, "site_sessions-INITIAL_FORMS": 0},
        } | changes
        data = {name: value for name, value in data.items() if value is not None}
        return self.client.post(reverse("admin:auth_user_change", args=[user.pk]), data)

    def test_pages_open(self):
        for query in ("", "?q=ali", "?is_active__exact=1", "?member__public__exact=1"):
            self.assertContains(self.client.get(reverse(LIST) + query), "ali@example.com")
        page = self.client.get(reverse("admin:auth_user_change", args=[self.user.pk]))
        self.assertContains(page, "/members/ali")
        self.assertContains(page, "Mening profilim")
        self.assertEqual(self.client.get(reverse("admin:auth_user_add")).status_code, 200)

    def test_block_signs_out_and_never_touches_admins(self):
        self.act("block", self.user, self.owner)
        self.owner.refresh_from_db()
        self.assertEqual((self.user.is_active, self.owner.is_active), (False, True))
        self.assertFalse(Session.objects.exists())
        self.act("unblock", self.user)
        self.assertTrue(self.user.is_active)

    def test_profile_actions(self):
        self.act("hide_profile", self.user)
        self.assertFalse(Member.objects.get(user=self.user).public)
        self.act("show_profile", self.user)
        self.assertTrue(Member.objects.get(user=self.user).public)
        self.act("sign_out", self.user)
        self.assertEqual(self.call("get", "me/", key=self.key).status_code, 401)

    def test_everything_is_edited_on_one_page(self):
        response = self.form(self.user, **{"member-0-name": "Yangi ism", "member-0-avatar": picture(), "email": "b@example.com"})
        self.assertEqual(response.status_code, 302)
        member = Member.objects.select_related("user").get(user=self.user)
        self.assertEqual((member.name, member.user.email), ("Yangi ism", "b@example.com"))
        self.assertTrue(member.avatar.name.endswith(".webp"))
        self.act("drop_avatar", self.user)
        self.assertFalse(Member.objects.get(user=self.user).avatar)

    def test_bad_picture_is_explained(self):
        response = self.form(self.user, **{"member-0-avatar": picture(4000, 2001)})
        self.assertContains(response, "Rasm o&#x27;lchami juda katta.")

    def test_unticking_active_signs_out(self):
        self.assertEqual(self.form(self.user, is_active=None).status_code, 302)
        self.assertFalse(Session.objects.exists())

    def test_own_account_cannot_be_deleted(self):
        page = self.client.get(reverse("admin:auth_user_delete", args=[self.owner.pk]))
        self.assertEqual(page.status_code, 403)
        for chosen, left in (([self.user, self.owner], 2), ([self.user], 1)):
            data = {"action": "delete_selected", "_selected_action": [user.pk for user in chosen], "post": "yes"}
            self.client.post(reverse(LIST), data)
            self.assertEqual(User.objects.count(), left)

    def test_new_account_gets_a_profile(self):
        data = {"username": "xodim", "email": "", "password1": PASSWORD, "password2": PASSWORD, "usable_password": "true"}
        self.assertEqual(self.client.post(reverse("admin:auth_user_add"), data).status_code, 302)
        self.assertEqual(Member.objects.get(user__username="xodim").name, "xodim")
