from datetime import date, timedelta

from django.contrib.auth.models import User
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from opensource.models import Program
from portfolio.models import Topic
from quizzes.models import Question, Quiz


def program(title="Nextcloud", **fields):
    return Program.objects.create(**{"title_uz": title, "body_uz": "Fayllar uchun joy", "published": True, **fields})


def quiz(title="Nextcloud testi", **fields):
    item = Quiz.objects.create(**{"title_uz": title, "published": True, **fields})
    Question.objects.create(quiz=item, text_uz="2 + 2 nechchi?", options_uz="3\n*4")
    return item


def slugs(items):
    return [item["slug"] for item in items]


class ProgramTests(TestCase):
    def setUp(self):
        cache.clear()

    def get(self, path, status=200):
        response = self.client.get(f"/api/v1/{path}")
        self.assertEqual(response.status_code, status)
        return response.json()

    def test_drafts_and_future_programs_are_hidden(self):
        shown = program()
        hidden = [program("Immich", published=False), program("Blender", published_at=timezone.now() + timedelta(days=1))]
        self.assertEqual(slugs(self.get("programs/")["items"]), [shown.slug])
        self.assertEqual(slugs(self.get("site/")["programs"]), [shown.slug])
        for item in hidden:
            self.get(f"programs/{item.slug}/", 404)

    def test_preview_link_opens_its_own_draft_only(self):
        item, other = program(published=False), program("Immich", published=False)
        self.assertTrue(self.get(f"programs/{item.slug}/?preview={item.preview_token()}")["draft"])
        self.get(f"programs/{item.slug}/?preview={other.preview_token()}", 404)
        # A quiz with the same id must not open the program either.
        self.get(f"programs/{item.slug}/?preview={Quiz(pk=item.pk).preview_token()}", 404)

    def test_page_has_everything_about_the_program(self):
        test = quiz()
        item = program(
            replaces="Google Drive",
            license="AGPL-3.0",
            install_uz="### 1-qadam",
            tested_version="35.0.4",
            tested_at=date(2026, 12, 27),
            quiz=test,
            video_url="https://www.youtube.com/watch?v=abc",
        )
        data = self.get(f"programs/{item.slug}/")
        self.assertEqual((data["replaces"], data["install"], data["tested_at"]), ("Google Drive", "### 1-qadam", "2026-12-27"))
        self.assertEqual(data["quiz"]["slug"], test.slug)
        self.assertFalse(data["draft"])
        self.assertEqual(self.get(f"quizzes/{test.slug}/")["program"]["slug"], item.slug)

    def test_hidden_quiz_or_program_isnt_given_away(self):
        item = program(quiz=quiz(published=False))
        self.assertIsNone(self.get(f"programs/{item.slug}/")["quiz"])
        test = quiz("Ochiq test")
        program("Immich", quiz=test, published=False)
        self.assertIsNone(self.get(f"quizzes/{test.slug}/")["program"])

    def test_english_side(self):
        program("Immich")
        program(body_en="A place for files", install_uz="Qadam", install_en="Step")
        items = self.get("programs/?lang=en")["items"]
        self.assertEqual([(item["title"], item["lang"]) for item in items], [("Nextcloud", "en"), ("Immich", "uz")])
        self.assertEqual(self.get("programs/nextcloud/?lang=en")["install"], "Step")

    def test_topics_filter_programs(self):
        cloud = program()
        cloud.topics.add(Topic.objects.get(slug="cloud"))
        program("Blender")
        data = self.get("programs/?topic=cloud")
        self.assertEqual((slugs(data["items"]), slugs(data["topics"])), (["nextcloud"], ["cloud"]))
        self.assertEqual(slugs(self.get("site/?topic=cloud")["programs"]), ["nextcloud"])
        self.assertIn("cloud", slugs(self.get("site/")["topics"]))

    def test_half_filled_fields_are_refused(self):
        for fields in (
            {"body_en": "Text", "install_uz": "Qadam"},
            {"tested_version": "35.0.4"},
            {"tested_at": date(2026, 12, 27)},
            {"site_url": "javascript:alert(1)"},
        ):
            with self.subTest(fields), self.assertRaises(ValidationError):
                Program(title_uz="Nextcloud", slug="nextcloud", body_uz="Matn", **fields).full_clean()

    def test_a_reader_who_wrote_the_page_is_named(self):
        item = program(author_name="Ali Valiyev", author_github="https://github.com/ali-v")
        item.full_clean()
        item.save()
        self.assertEqual(self.get(f"programs/{item.slug}/")["author"], {"name": "Ali Valiyev", "github": "ali-v"})
        self.assertIsNone(self.get(f"programs/{program('Boshqa').slug}/")["author"])
        item.author_name = ""
        with self.assertRaises(ValidationError):
            item.full_clean()

    def test_deleting_the_quiz_keeps_the_program(self):
        item = program(quiz=quiz())
        Quiz.objects.all().delete()
        item.refresh_from_db()
        self.assertIsNone(item.quiz_id)


class ProgramAdminTests(TestCase):
    def test_owner_adds_a_program(self):
        self.client.force_login(User.objects.create_superuser("egasi", password="tog-shamoli-42"))
        add = reverse("admin:opensource_program_add")
        self.assertEqual(self.client.get(add).status_code, 200)
        now = timezone.localtime()
        response = self.client.post(
            add,
            {
                **{"published": "on", "title_uz": "Nextcloud", "body_uz": "Matn", "quiz": quiz().pk},
                **{"published_at_0": now.strftime("%Y-%m-%d"), "published_at_1": now.strftime("%H:%M:%S")},
            },
        )
        self.assertEqual(response.status_code, 302)
        page = self.client.get(reverse("admin:opensource_program_change", args=[Program.objects.get().pk]))
        self.assertContains(page, "/open-source/nextcloud?preview=")
        self.assertContains(self.client.get(reverse("admin:opensource_program_changelist")), "Nextcloud")
