import re
from datetime import timedelta
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from django.contrib.auth.models import User
from django.core import mail
from django.test import override_settings
from django.utils import timezone

from accounts.models import Identity, Session
from accounts.providers import Google, Person, ProviderError, Telegram

from .base import PASSWORD, ApiTest

READY = {"google": ("g-id", "g-secret"), "telegram": ("123456", "tg-secret"), "github": ("gh-id", "gh-secret")}
KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)


@override_settings(LOGIN_PROVIDERS=READY, PUBLIC_URL="https://example.uz", EMAIL_HOST="")
class ProviderTests(ApiTest):
    def begin(self, name="github", key=None, current=None):
        if key:
            return self.call("post", f"me/connect/{name}/", {"current": current or PASSWORD}, key).json()
        return self.call("post", f"providers/{name}/start/").json()

    def end(self, begun, person=None, name="github", key=None, **changes):
        state = parse_qs(urlparse(begun["url"]).query)["state"][0]
        person = person or Person("77", "Ali Valiyev", "Ali-V")
        with patch(f"accounts.providers.{'GitHub' if name == 'github' else 'Telegram'}.person", return_value=person):
            data = {"flow": begun["flow"], "state": state, "code": "c", "device": "Chrome"} | changes
            return self.call("post", f"providers/{name}/finish/", data, key)

    def test_unset_methods_do_not_exist(self):
        with override_settings(LOGIN_PROVIDERS={"google": ("", ""), "telegram": ("", ""), "github": ("id", "")}):
            off = {"email": False, "google": False, "telegram": False, "github": False}
            self.assertEqual(self.call("get", "options/").json(), off)
            for name in ("google", "telegram", "github", "boshqa"):
                self.assertEqual(self.call("post", f"providers/{name}/start/").status_code, 404)

    def test_start_address_has_everything_the_provider_needs(self):
        query = parse_qs(urlparse(self.begin("telegram")["url"]).query)
        self.assertEqual(query["redirect_uri"], ["https://example.uz/auth/telegram/callback"])
        self.assertEqual((query["scope"], query["code_challenge_method"]), (["openid profile"], ["S256"]))
        self.assertNotIn("secret", str(query))

    def test_first_visit_opens_a_hidden_account_and_the_next_one_returns_to_it(self):
        first = self.end(self.begin())
        self.assertEqual((first.status_code, first.json()["new"]), (201, True))
        me = self.call("get", "me/", key=first.json()["key"]).json()
        self.assertEqual((me["username"], me["name"], me["public"], me["has_password"]), ("ali_v", "Ali Valiyev", False, False))
        second = self.end(self.begin(), Person("77", "Boshqa ism", "yangi"))
        self.assertEqual((second.json()["new"], User.objects.count()), (False, 1))

    def test_taken_and_reserved_names_get_another_login(self):
        self.member("ali_v")
        self.end(self.begin())
        self.end(self.begin(), Person("78", "Ega", "admin"))
        self.end(self.begin(), Person("79", "", ""))
        names = set(User.objects.values_list("username", flat=True))
        self.assertEqual(len(names), 4)
        self.assertNotIn("admin", names)

    def test_wrong_state_old_flow_and_other_provider_are_refused(self):
        begun = self.begin()
        self.assertRefused(self.end(begun, state="boshqa"), form="provider")
        self.assertRefused(self.end(begun, flow=begun["flow"] + "x"), form="provider")
        self.assertRefused(self.end(begun, code=""), form="provider")
        self.assertRefused(self.end(begun, name="telegram"), form="provider")
        self.assertFalse(User.objects.exists())

    def test_blocked_account_stays_blocked(self):
        self.end(self.begin())
        User.objects.update(is_active=False)
        self.assertRefused(self.end(self.begin()), form="blocked")

    def test_connect_and_disconnect(self):
        user, key = self.member("ali")
        self.assertRefused(self.call("post", "me/connect/github/", {"current": "xato"}, key), current="wrong")
        self.assertEqual(self.end(self.begin(key=key), key=key).json(), {"linked": "github"})
        self.assertEqual(self.end(self.begin()).json()["new"], False)
        self.assertEqual(self.call("get", "me/", key=key).json()["identities"], {"github": "Ali-V"})
        self.assertEqual(self.call("delete", "me/connect/github/", {"current": PASSWORD}, key).status_code, 204)
        self.assertFalse(Identity.objects.exists())

    def test_connection_is_finished_only_by_the_account_that_started_it(self):
        _, ali = self.member("ali")
        _, vali = self.member("vali")
        begun = self.begin(key=ali)
        self.assertRefused(self.end(begun, key=vali), form="provider")
        self.assertRefused(self.end(begun), form="provider")

    def test_one_github_account_cannot_belong_to_two_people(self):
        self.end(self.begin())
        _, key = self.member("vali")
        self.assertRefused(self.end(self.begin(key=key), key=key), form="linked_elsewhere")

    def test_last_way_in_cannot_be_removed(self):
        key = self.end(self.begin()).json()["key"]
        self.assertRefused(self.call("delete", "me/connect/github/", {}, key), form="last")
        self.assertEqual(self.call("post", "me/password/", {"password": "yangi-parol-99"}, key).status_code, 204)
        data = {"current": "yangi-parol-99"}
        self.assertEqual(self.call("delete", "me/connect/github/", data, key).status_code, 204)

    def test_account_without_a_password_must_sign_in_again_for_big_changes(self):
        key = self.end(self.begin()).json()["key"]
        Session.objects.update(created_at=timezone.now() - timedelta(minutes=16))
        for method, path in (("post", "me/password/"), ("post", "me/remove/"), ("patch", "me/account/")):
            self.assertRefused(self.call(method, path, {"password": "yangi-parol-99"}, key), form="reauth")

    def test_telegram_answer_must_be_signed_and_meant_for_this_site(self):
        def token(key=KEY, **changes):
            claims = {"iss": "https://oauth.telegram.org", "aud": "123456", "sub": "5", "exp": timezone.now() + timedelta(hours=1)}
            return jwt.encode(claims | changes, key, "RS256")

        telegram = Telegram()
        with patch("accounts.providers.key_client") as client:
            client.return_value.get_signing_key_from_jwt.return_value.key = KEY.public_key()
            self.assertEqual(telegram.claims(token())["sub"], "5")
            self.assertEqual(telegram.claims(token(aud=123456))["sub"], "5")
            bad = [
                token(aud="999"),
                token(iss="https://boshqa.uz"),
                token(exp=timezone.now() - timedelta(hours=1)),
                token(rsa.generate_private_key(public_exponent=65537, key_size=2048)),
                jwt.encode({"iss": "https://oauth.telegram.org", "aud": "123456", "sub": "5", "exp": 9999999999}, None, "none"),
            ]
            for value in bad:
                with self.assertRaises(ProviderError):
                    telegram.claims(value)

    def test_google_opens_an_account_without_asking_for_the_email(self):
        begun = self.begin("google")
        query = parse_qs(urlparse(begun["url"]).query)
        self.assertTrue(begun["url"].startswith("https://accounts.google.com/"))
        self.assertEqual(query["redirect_uri"], ["https://example.uz/auth/google/callback"])
        self.assertEqual(query["scope"], ["openid profile"])
        claims = {"iss": "https://accounts.google.com", "aud": "g-id", "sub": "1099", "name": "Ali Valiyev"}
        token = jwt.encode(claims | {"exp": timezone.now() + timedelta(hours=1)}, KEY, "RS256")
        with patch("accounts.providers.key_client") as client, patch("accounts.providers.fetch") as fetch:
            client.return_value.get_signing_key_from_jwt.return_value.key = KEY.public_key()
            fetch.return_value = {"id_token": token}
            data = {"flow": begun["flow"], "state": query["state"][0], "code": "c"}
            answer = self.call("post", "providers/google/finish/", data)
            # An answer signed by another provider doesn't pass as Google's.
            with self.assertRaises(ProviderError):
                Telegram().claims(token)
        self.assertEqual((answer.status_code, answer.json()["new"]), (201, True))
        client.assert_any_call(Google.keys)
        address, form = fetch.call_args.args
        self.assertEqual((address, form["client_secret"]), (Google.token, "g-secret"))
        identity = Identity.objects.select_related("user__member").get()
        self.assertEqual((identity.provider, identity.subject, identity.label), ("google", "1099", "Ali Valiyev"))
        self.assertEqual((identity.user.member.name, identity.user.email), ("Ali Valiyev", ""))

    def test_exchange_sends_the_secret_and_reads_the_person(self):
        answers = [{"access_token": "t"}, {"id": 77, "login": "ali-v", "name": None}]
        with patch("accounts.providers.fetch", side_effect=answers) as fetch:
            begun = self.begin()
            state = parse_qs(urlparse(begun["url"]).query)["state"][0]
            data = {"flow": begun["flow"], "state": state, "code": "c"}
            self.assertEqual(self.call("post", "providers/github/finish/", data).status_code, 201)
        form = fetch.call_args_list[0].args[1]
        self.assertEqual((form["client_secret"], form["code"], len(form["code_verifier"])), ("gh-secret", "c", 64))
        self.assertEqual(User.objects.get().member.name, "ali_v")

    def test_provider_failure_is_reported_quietly(self):
        begun = self.begin()
        state = parse_qs(urlparse(begun["url"]).query)["state"][0]
        with patch("accounts.providers.urlopen", side_effect=OSError("uzildi")), self.assertLogs("accounts.views"):
            data = {"flow": begun["flow"], "state": state, "code": "c"}
            self.assertRefused(self.call("post", "providers/github/finish/", data), form="provider")


@override_settings(EMAIL_HOST="smtp.example.com")
class EmailCodeTests(ApiTest):
    def ask(self, email="Ali@example.com", **more):
        return self.call("post", "code/", {"email": email, "lang": "uz"}, **more)

    def code(self):
        return re.search(r"\b\d{6}\b", mail.outbox[-1].body).group()

    def confirm(self, flow, code):
        return self.call("post", "code/confirm/", {"flow": flow, "code": code, "device": "Chrome"})

    def test_code_opens_an_account_and_later_signs_in(self):
        for new in (True, False):
            flow = self.ask().json()["flow"]
            self.assertEqual(self.confirm(flow, self.code()).json()["new"], new)
        user = User.objects.get()
        self.assertEqual((user.email, user.member.public), ("ali@example.com", False))
        self.assertNotIn("ali", user.username)

    def test_code_works_once_and_only_in_the_browser_that_asked(self):
        flow = self.ask().json()["flow"]
        self.assertRefused(self.confirm("boshqa", self.code()), code="wrong")
        self.assertEqual(self.confirm(flow, self.code()).status_code, 201)
        self.assertRefused(self.confirm(flow, self.code()), code="wrong")

    def test_five_wrong_codes_burn_it(self):
        flow = self.ask().json()["flow"]
        wrong = "000000" if self.code() != "000000" else "111111"
        for _ in range(5):
            self.assertRefused(self.confirm(flow, wrong), code="wrong")
        self.assertRefused(self.confirm(flow, self.code()), code="wrong")

    def test_one_address_gets_five_letters_an_hour(self):
        for number in range(5):
            self.assertEqual(self.ask(ip=f"198.51.100.{number}").status_code, 201)
        self.assertEqual(self.ask(ip="198.51.100.9").status_code, 429)

    def test_unconfirmed_email_of_an_account_does_not_open_it(self):
        self.member("begona", email="ali@example.com")
        flow = self.ask().json()["flow"]
        self.assertRefused(self.confirm(flow, self.code()), form="unconfirmed")

    def test_email_is_confirmed_from_settings_and_dropped_when_changed(self):
        _, key = self.member("ali", email="ali@example.com")
        flow = self.call("post", "me/code/", {"lang": "en"}, key).json()["flow"]
        self.assertIn("Your code", mail.outbox[-1].body)
        # A confirmation code can't be used to sign in elsewhere.
        self.assertRefused(self.confirm(flow, "000000"), code="wrong")
        done = self.call("post", "me/code/confirm/", {"flow": flow, "code": self.code()}, key)
        self.assertEqual(done.json(), {"linked": "email"})
        self.assertEqual(self.call("get", "me/", key=key).json()["identities"], {"email": "ali@example.com"})
        data = {"username": "ali", "email": "yangi@example.com", "current": PASSWORD}
        self.call("patch", "me/account/", data, key)
        self.assertEqual(self.call("get", "me/", key=key).json()["identities"], {})
