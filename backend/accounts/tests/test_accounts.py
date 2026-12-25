import re
from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.core import mail
from django.test import override_settings
from django.utils import timezone

from accounts.models import Identity, Member, Session

from .base import PASSWORD, ApiTest, picture


class SignupTests(ApiTest):
    def test_new_account_is_signed_in(self):
        response = self.signup("Ali_V", email="ali@example.com")
        self.assertEqual(response.status_code, 201)
        me = self.call("get", "me/", key=response.json()["key"]).json()
        self.assertEqual((me["username"], me["name"], me["email"]), ("ali_v", "Ali Valiyev", "ali@example.com"))
        self.assertEqual((me["staff"], me["admin"], me["public"], me["has_password"]), (False, None, True, True))

    def test_bad_values_come_back_as_codes(self):
        self.member("ali")
        cases = {
            "username": [
                *(("ALI", "taken"), ("admin", "taken"), ("shakhzodtojiev", "taken")),
                *(("a", "invalid"), ("1ali", "invalid"), ("a li", "invalid")),
            ],
            "password": [("qisqa1", "password_too_short"), ("password123", "password_too_common"), ("83920175566", "password_entirely_numeric")],
            "email": [("email-emas", "invalid")],
            "name": [("  ", "blank"), ("a" * 61, "max_length")],
        }
        for field, values in cases.items():
            for value, code in values:
                with self.subTest(field=field, value=value):
                    self.assertRefused(self.signup(**{"username": "vali", field: value}), **{field: code})

    def test_password_like_the_name_is_refused(self):
        self.assertRefused(self.signup("vali_karimov", password="vali_karimov1"), password="password_too_similar")

    def test_signups_from_one_address_are_limited(self):
        for number in range(20):
            self.assertEqual(self.signup(f"odam{number}").status_code, 201)
        self.assertEqual(self.signup("yana").status_code, 429)


class LoginTests(ApiTest):
    def login(self, login="ali", password=PASSWORD, ip="203.0.113.1"):
        return self.call("post", "login/", {"login": login, "password": password, "device": "Safari"}, ip=ip)

    def test_login_by_name_or_email_in_any_case(self):
        self.member("ali", email="Ali@example.com")
        for login in ("ali", " ALI ", "ali@EXAMPLE.com"):
            self.assertEqual(self.login(login).status_code, 200)
        self.assertRefused(self.login(password="xato"), form="wrong")
        self.assertRefused(self.login("yoq"), form="wrong")

    def test_someone_elses_signup_does_not_break_email_login(self):
        self.member("begona", email="ali@example.com", password="boshqa-parol-77")
        ali, _ = self.member("ali", email="ali@example.com")
        # Until the email is confirmed it belongs to the oldest account.
        self.assertRefused(self.login("ali@example.com"), form="wrong")
        Identity.objects.create(user=ali, provider="email", subject="ali@example.com")
        key = self.login("ali@example.com").json()["key"]
        self.assertEqual(self.call("get", "me/", key=key).json()["username"], "ali")

    def test_nobody_can_block_the_admins_email_login(self):
        User.objects.create_superuser("ega", "ega@example.com", PASSWORD)
        self.member("ali", email="ega@example.com", password="boshqa-parol-77")
        key = self.login("ega@example.com").json()["key"]
        self.assertEqual(self.call("get", "me/", key=key).json()["username"], "ega")

    def test_blocked_account_is_told_only_with_the_right_password(self):
        user, key = self.member("ali")
        User.objects.filter(pk=user.pk).update(is_active=False)
        self.assertEqual(self.call("get", "me/", key=key).status_code, 401)
        self.assertRefused(self.login(), form="blocked")
        self.assertRefused(self.login(password="xato"), form="wrong")

    def test_guessing_is_limited_but_does_not_lock_the_owner_out(self):
        self.member("ali")
        for _ in range(15):
            self.assertEqual(self.login(password="xato", ip="198.51.100.1").status_code, 400)
        for _ in range(300):
            self.assertEqual(self.login(password="xato", ip="198.51.100.1").status_code, 429)
        self.assertEqual(self.login().status_code, 200)

    def test_guessing_from_many_addresses_is_limited_too(self):
        self.member("ali")
        for number in range(200 - 1):
            self.assertEqual(self.login(password="xato", ip=f"198.51.100.{number}").status_code, 400)
        self.assertEqual(self.login(ip="203.0.113.7").status_code, 200)
        self.assertEqual(self.login(ip="203.0.113.8").status_code, 429)

    def test_look_alike_letters_do_not_reach_the_account(self):
        self.member("ali_i")
        self.assertRefused(self.login("alı_ı"), form="wrong")

    def test_strange_values_do_not_break_login(self):
        for data in ([], {"login": ["a"], "password": {"b": 1}}, {"login": None}, {"login": "a\0", "password": "\0"}):
            self.assertRefused(self.call("post", "login/", data), form="wrong")

    def test_admin_panel_also_accepts_email(self):
        User.objects.create_superuser("ega", "ega@example.com", PASSWORD)
        self.assertTrue(self.client.login(username="ega@example.com", password=PASSWORD))


class SessionTests(ApiTest):
    def test_devices_are_listed_and_signed_out(self):
        user, first = self.member("ali")
        second = self.call("post", "login/", {"login": "ali", "password": PASSWORD, "device": "Telefon"}).json()["key"]
        devices = self.call("get", "me/sessions/", key=first).json()
        self.assertEqual({(d["device"], d["current"]) for d in devices}, {("Chrome", True), ("Telefon", False)})
        other = next(d["id"] for d in devices if not d["current"])
        self.assertEqual(self.call("delete", f"me/sessions/{other}/", key=first).status_code, 204)
        self.assertEqual(self.call("get", "me/", key=second).status_code, 401)

    def test_another_persons_device_cannot_be_touched(self):
        self.member("ali")
        _, key = self.member("vali")
        ali = Session.objects.get(user__username="ali")
        self.assertEqual(self.call("delete", f"me/sessions/{ali.pk}/", key=key).status_code, 404)

    def test_key_is_not_stored_and_expires(self):
        _, key = self.member("ali")
        self.assertFalse(Session.objects.filter(key_hash=key).exists())
        Session.objects.update(seen_at=timezone.now() - settings.SITE_SESSION_AGE - timedelta(minutes=1))
        self.assertEqual(self.call("get", "me/", key=key).status_code, 401)

    def test_logout(self):
        _, key = self.member("ali")
        self.assertEqual(self.call("post", "logout/", key=key).status_code, 204)
        self.assertEqual(self.call("get", "me/", key=key).status_code, 401)

    def test_password_set_in_the_admin_panel_signs_everyone_out(self):
        user, key = self.member("ali")
        user.set_password("yangi-parol-99")
        user.save()
        self.assertEqual(self.call("get", "me/", key=key).status_code, 401)
        self.assertFalse(Session.objects.exists())


class ProfileTests(ApiTest):
    def test_profile_is_edited_and_links_are_cleaned(self):
        _, key = self.member("ali")
        data = {
            "name": "Ali",
            "about": "Backend yozaman",
            "website": "ali.uz",
            "telegram": "https://t.me/ali_v",
            "github": "@ali-v",
        }
        me = self.call("patch", "me/", data, key).json()
        self.assertEqual((me["website"], me["telegram"], me["github"]), ("https://ali.uz", "ali_v", "ali-v"))
        card = self.call("get", "members/ALI/").json()
        self.assertEqual((card["name"], card["about"]), ("Ali", "Backend yozaman"))
        self.assertNotIn("email", card)

    def test_long_address_and_line_breaks(self):
        _, key = self.member("ali")
        self.assertRefused(self.call("patch", "me/", {"website": "a" * 190 + ".uz"}, key), website="max_length")
        self.assertEqual(self.call("patch", "me/", {"name": "Ali\n\nValiyev"}, key).json()["name"], "Ali Valiyev")

    def test_dangerous_links_are_refused(self):
        _, key = self.member("ali")
        for field, value in (("website", "javascript://x.uz/%0aalert(1)"), ("telegram", "a/../b"), ("github", "a b")):
            self.assertRefused(self.call("patch", "me/", {field: value}, key), **{field: "invalid"})

    def test_rights_cannot_be_changed_through_the_profile(self):
        user, key = self.member("ali")
        self.call("patch", "me/", {"is_staff": True, "user": 1, "staff": True, "username": "boshqa"}, key)
        user.refresh_from_db()
        self.assertEqual((user.is_staff, user.username), (False, "ali"))

    def test_hidden_and_blocked_profiles_look_missing(self):
        user, key = self.member("ali")
        self.call("patch", "me/", {"public": False}, key)
        self.assertEqual(self.call("get", "members/ali/").status_code, 404)
        self.call("patch", "me/", {"public": True}, key)
        User.objects.filter(pk=user.pk).update(is_active=False)
        self.assertEqual(self.call("get", "members/ali/").status_code, 404)

    def test_admin_profile_starts_hidden_and_shows_the_panel_link_to_the_admin_only(self):
        User.objects.create_superuser("ega", "", PASSWORD)
        self.assertEqual(self.call("get", "members/ega/").status_code, 404)
        key = self.call("post", "login/", {"login": "ega", "password": PASSWORD}).json()["key"]
        self.assertEqual(self.call("get", "me/", key=key).json()["admin"], f"/{settings.ADMIN_PATH}/")

    def test_everything_personal_needs_a_key(self):
        self.assertEqual(self.call("get", "members/a%00/").status_code, 404)
        for method, path in (("get", "me/"), ("put", "me/avatar/"), ("get", "me/sessions/"), ("post", "me/remove/")):
            self.assertEqual(self.call(method, path).status_code, 401)
            self.assertEqual(self.call(method, path, key="yolgon").status_code, 401)


class AvatarTests(ApiTest):
    def put(self, key, file):
        return self.call("put", "me/avatar/", {"avatar": file}, key, "multipart")

    def files(self):
        return list(Path(settings.MEDIA_ROOT).iterdir())

    def test_avatar_is_cropped_replaced_and_removed_with_its_file(self):
        from PIL import Image

        _, key = self.member("ali")
        with self.captureOnCommitCallbacks(execute=True):
            self.assertEqual(self.put(key, picture()).status_code, 204)
        first = self.files()[0]
        with Image.open(first) as image:
            self.assertEqual((image.size, image.format), ((512, 512), "WEBP"))
        with self.captureOnCommitCallbacks(execute=True):
            self.put(key, picture(kind="JPEG"))
        self.assertEqual(len(self.files()), 1)
        self.assertNotIn(first, self.files())
        with self.captureOnCommitCallbacks(execute=True):
            self.call("delete", "me/avatar/", key=key)
        self.assertEqual((self.files(), self.call("get", "me/", key=key).json()["avatar"]), ([], None))

    def test_phone_photo_with_a_second_picture_inside(self):
        from io import BytesIO

        from django.core.files.uploadedfile import SimpleUploadedFile
        from PIL import Image

        out = BytesIO()
        first, second = Image.new("RGB", (800, 600)), Image.new("RGB", (800, 600), "red")
        first.save(out, "MPO", save_all=True, append_images=[second])
        _, key = self.member("ali")
        self.assertEqual(self.put(key, SimpleUploadedFile("a.jpg", out.getvalue())).status_code, 204)

    def test_other_files_are_refused(self):
        from django.core.files.uploadedfile import SimpleUploadedFile

        _, key = self.member("ali")
        svg = SimpleUploadedFile("a.png", b"<svg onload='alert(1)'/>")
        self.assertRefused(self.put(key, svg), avatar="invalid")
        self.assertRefused(self.put(key, picture(kind="GIF")), avatar="invalid")
        self.assertRefused(self.put(key, SimpleUploadedFile("a.png", b"0" * (5 * 1024 * 1024 + 1))), avatar="too_large")
        self.assertRefused(self.put(key, picture(4000, 2001)), avatar="too_large")
        self.assertEqual(self.files(), [])


class GuardedTests(ApiTest):
    def test_login_and_email_change_needs_the_password(self):
        user, key = self.member("ali")
        data = {"username": "ali_yangi", "email": "yangi@example.com", "current": "xato"}
        self.assertRefused(self.call("patch", "me/account/", data, key), current="wrong")
        self.assertEqual(self.call("patch", "me/account/", data | {"current": PASSWORD}, key).status_code, 204)
        user.refresh_from_db()
        self.assertEqual((user.username, user.email), ("ali_yangi", "yangi@example.com"))

    def test_own_reserved_name_is_kept(self):
        User.objects.create_superuser("shakhzod", "", PASSWORD)
        key = self.call("post", "login/", {"login": "shakhzod", "password": PASSWORD}).json()["key"]
        data = {"username": "shakhzod", "email": "men@example.com", "current": PASSWORD}
        self.assertEqual(self.call("patch", "me/account/", data, key).status_code, 204)

    def test_only_the_owner_can_take_a_reserved_name(self):
        owner = User.objects.create_superuser("shakhzod", "", PASSWORD)
        helper = User.objects.create_user("yordamchi", "", PASSWORD, is_staff=True)
        for user, code in ((helper, 400), (owner, 204)):
            key = self.call("post", "login/", {"login": user.username, "password": PASSWORD}).json()["key"]
            data = {"username": "ShakhzodTojiev", "email": "", "current": PASSWORD}
            self.assertEqual(self.call("patch", "me/account/", data, key).status_code, code)
        owner.refresh_from_db()
        self.assertEqual(owner.username, "shakhzodtojiev")
        self.assertEqual(
            self.call("post", "login/", {"login": "shakhzodtojiev", "password": PASSWORD}).status_code, 200
        )

    def test_password_change_keeps_this_device_only(self):
        _, key = self.member("ali")
        other = self.call("post", "login/", {"login": "ali", "password": PASSWORD}).json()["key"]
        data = {"current": PASSWORD, "password": "yangi-parol-99"}
        self.assertEqual(self.call("post", "me/password/", data, key).status_code, 204)
        self.assertEqual(self.call("get", "me/", key=key).status_code, 200)
        self.assertEqual(self.call("get", "me/", key=other).status_code, 401)

    def test_account_is_removed_with_everything(self):
        user, key = self.member("ali")
        self.assertRefused(self.call("post", "me/remove/", {"current": "xato"}, key), current="wrong")
        self.assertEqual(self.call("post", "me/remove/", {"current": PASSWORD}, key).status_code, 204)
        self.assertFalse(User.objects.filter(pk=user.pk).exists() or Member.objects.exists() or Session.objects.exists())

    def test_admin_cannot_remove_themselves_from_the_site(self):
        User.objects.create_superuser("ega", "", PASSWORD)
        key = self.call("post", "login/", {"login": "ega", "password": PASSWORD}).json()["key"]
        self.assertRefused(self.call("post", "me/remove/", {"current": PASSWORD}, key), form="staff")


@override_settings(EMAIL_HOST="smtp.example.com")
class ResetTests(ApiTest):
    def ask(self, login):
        return self.call("post", "forgot/", {"login": login, "lang": "uz"})

    def link(self):
        return re.search(r"/password/([^/]+)/(\S+)", mail.outbox[-1].body).groups()

    def test_answer_is_the_same_for_unknown_accounts(self):
        self.member("ali", email="ali@example.com")
        self.assertEqual((self.ask("ali").status_code, self.ask("yoq").status_code), (202, 202))
        self.assertEqual([m.to for m in mail.outbox], [["ali@example.com"]])

    def test_link_sets_a_new_password_once_and_signs_out_others(self):
        user, key = self.member("ali", email="ali@example.com")
        Identity.objects.create(user=user, provider="github", subject="1", label="begona")
        self.ask("ali@example.com")
        uid, token = self.link()
        data = {"uid": uid, "token": token, "password": "yangi-parol-99"}
        new = self.call("post", "reset/", data).json()["key"]
        self.assertEqual(self.call("get", "me/", key=key).status_code, 401)
        # The email is confirmed now, and the method linked before that is gone.
        self.assertEqual(self.call("get", "me/", key=new).json()["identities"], {"email": "ali@example.com"})
        self.assertRefused(self.call("post", "reset/", data), form="expired")

    def test_letter_has_no_text_from_the_account_name(self):
        self.member("ali", email="ali@example.com", name="Yutuq https://yolgon.example")
        self.ask("ali")
        self.assertNotIn("yolgon", mail.outbox[-1].body)

    def test_blocked_requests_do_not_use_up_the_daily_letters(self):
        self.member("ali", email="ali@example.com")
        for _ in range(500):
            self.call("post", "code/", {"email": "a@example.com"}, ip="198.51.100.1")
        self.ask("ali")
        self.assertEqual(mail.outbox[-1].to, ["ali@example.com"])

    def test_broken_links_are_refused(self):
        for uid in ("", "%%%", "OTk5", "aGVsbG8"):
            data = {"uid": uid, "token": "x-y", "password": "yangi-parol-99"}
            self.assertRefused(self.call("post", "reset/", data), form="expired")

    @override_settings(EMAIL_HOST="")
    def test_nothing_is_sent_without_a_mail_server(self):
        self.member("ali", email="ali@example.com")
        self.assertEqual(self.ask("ali").status_code, 202)
        self.assertEqual(mail.outbox, [])
        self.assertFalse(self.call("get", "options/").json()["email"])
