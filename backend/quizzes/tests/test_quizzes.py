from datetime import timedelta

from django.contrib.auth.models import User
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from portfolio.models import Post, Topic
from quizzes.models import Question, Quiz


def question(quiz, text="2 + 2 nechchi?", options="3\n*4\n5", **fields):
    return Question.objects.create(quiz=quiz, text_uz=text, options_uz=options, **fields)


def quiz(title="Docker asoslari", topic=None, questions=1, **fields):
    item = Quiz.objects.create(**{"title_uz": title, "published": True, **fields})
    for number in range(questions):
        question(item, f"{number + 1}-savol")
    if topic:
        item.topics.add(Topic.objects.get(slug=topic))
    return item


class QuizTests(TestCase):
    def setUp(self):
        cache.clear()

    def listed(self, query=""):
        return [item["slug"] for item in self.client.get(f"/api/v1/quizzes/{query}").json()["items"]]

    def check(self, item, answers, query="", ip="203.0.113.1"):
        return self.client.post(
            f"/api/v1/quizzes/{item.slug}/check/{query}",
            {"answers": answers},
            content_type="application/json",
            headers={"X-Forwarded-For": ip},
        )

    def test_draft_future_and_empty_quizzes_are_hidden(self):
        shown = quiz()
        hidden = [
            quiz("Qoralama", published=False),
            quiz("Ertaga", published_at=timezone.now() + timedelta(days=1)),
            quiz("Savolsiz", questions=0),
        ]
        self.assertEqual(self.listed(), [shown.slug])
        self.assertEqual([item["slug"] for item in self.client.get("/api/v1/site/").json()["quizzes"]], [shown.slug])
        for item in hidden:
            self.assertEqual(self.client.get(f"/api/v1/quizzes/{item.slug}/").status_code, 404)
            self.assertEqual(self.check(item, {}).status_code, 404)

    def test_topics_filter_quizzes(self):
        quiz("Bulut", topic="cloud")
        quiz("Django", topic="backend")
        self.assertEqual(self.listed("?topic=cloud"), ["bulut"])
        site = self.client.get("/api/v1/site/?topic=backend").json()
        self.assertEqual([item["slug"] for item in site["quizzes"]], ["django"])
        self.assertEqual([topic["slug"] for topic in site["topics"]], ["backend", "cloud"])

    def test_the_page_never_gives_the_right_answer_away(self):
        item = quiz(questions=0)
        question(item, options="* 3 \n\n4", explanation_uz="Sababi shu")
        response = self.client.get(f"/api/v1/quizzes/{item.slug}/")
        self.assertEqual(response.json()["questions"][0]["options"], ["3", "4"])
        self.assertEqual(set(response.json()["questions"][0]), {"id", "text", "options"})
        for secret in ("*", "correct", "Sababi"):
            self.assertNotIn(secret, response.content.decode())

    def test_score(self):
        item = quiz(questions=0)
        first = question(item, "Birinchi", "*a\nb", position=1, explanation_uz="Chunki a")
        second = question(item, "Ikkinchi", "a\nb\n*c", position=2)
        response = self.check(item, {first.pk: 0, second.pk: 1})
        self.assertEqual(
            response.json(),
            {
                "score": 1,
                "total": 2,
                "saved": None,
                "questions": [
                    {"id": first.pk, "correct": 0, "explanation": "Chunki a"},
                    {"id": second.pk, "correct": 2, "explanation": ""},
                ],
            },
        )

    def test_right_answers_stay_secret_until_all_are_answered(self):
        item = quiz(questions=2)
        first, second = item.questions.all()
        for wrong in (None, 3, -1, "1", True, 1.0, [1]):
            response = self.check(item, {first.pk: 1, second.pk: wrong})
            self.assertEqual((response.status_code, response.json()), (400, {"errors": {str(second.pk): "missing"}}))
        for body in ([], {"answers": 1}, {}):
            response = self.client.post(f"/api/v1/quizzes/{item.slug}/check/", body, content_type="application/json")
            self.assertEqual(set(response.json()["errors"]), {str(first.pk), str(second.pk)})

    def test_draft_can_be_tried_with_its_preview_link(self):
        draft = quiz("Qoralama", published=False)
        query = f"?preview={draft.preview_token()}"
        self.assertTrue(self.client.get(f"/api/v1/quizzes/{draft.slug}/{query}").json()["draft"])
        self.assertEqual(self.check(draft, {draft.questions.get().pk: 1}, query).json()["score"], 1)

    def test_an_article_link_does_not_open_a_quiz(self):
        draft = quiz("Qoralama", published=False)
        article = Post(pk=draft.pk, title_uz="Maqola")
        self.assertFalse(draft.opens_with(article.preview_token()))
        self.assertFalse(article.opens_with(draft.preview_token()))

    def test_english_needs_every_question(self):
        item = quiz(title_en="Docker basics", questions=0)
        question(item, "Savol", "*ha\nyo'q", text_en="Question", options_en="yes\n*no")
        url = f"/api/v1/quizzes/{item.slug}/?lang=en"
        data = self.client.get(url).json()
        self.assertEqual((data["lang"], data["title"], data["questions"][0]["options"]), ("en", "Docker basics", ["yes", "no"]))
        # The star counts only in the Uzbek answers.
        self.assertEqual(item.questions.get().correct, 0)
        question(item, "Tarjimasiz")
        self.assertEqual(self.client.get(url).json()["lang"], "uz")

    def test_limit(self):
        item = quiz()
        answers = {item.questions.get().pk: 1}
        for _ in range(120):
            self.assertEqual(self.check(item, answers).status_code, 200)
        self.assertEqual(self.check(item, answers).status_code, 429)
        self.assertEqual(self.check(item, answers, ip="203.0.113.2").status_code, 200)

    def test_queries_do_not_grow_with_the_list(self):
        quiz("Bir", topic="cloud", questions=3)
        with self.assertNumQueries(5):
            self.listed()
        for number in range(5):
            quiz(f"Yana {number}", topic="cloud", questions=3)
        with self.assertNumQueries(5):
            self.listed()


class QuestionTests(TestCase):
    def refused(self, options, **fields):
        with self.assertRaises(ValidationError) as caught:
            Question(text_uz="Savol", options_uz=options, **fields).clean()
        return set(caught.exception.message_dict)

    def test_answers_are_checked(self):
        for options in ("*bitta", "a\nb", "*a\n*b", "*\nb", "*a\na", "\n".join(["*x", *"abcdefgh"])):
            self.assertEqual(self.refused(options), {"options_uz"}, options)
        Question(text_uz="Savol", options_uz="*a\nb").clean()

    def test_translation_is_complete(self):
        for fields in ({"text_en": "Q", "options_en": "a"}, {"text_en": "Q"}, {"options_en": "a\nb"}):
            self.assertEqual(self.refused("*a\nb", **fields), {"options_en"})
        english = {"text_en": "Q", "options_en": "a\nb"}
        self.assertEqual(self.refused("*a\nb", explanation_uz="Sababi", **english), {"explanation_en"})
        Question(text_uz="Savol", options_uz="*a\nb", **english).clean()


class QuizAdminTests(TestCase):
    def setUp(self):
        self.client.force_login(User.objects.create_superuser("egasi", password="tog-shamoli-42"))

    def form(self, options):
        prefix = "questions-0-"
        fields = {"text_uz": "Savol", "options_uz": options, "explanation_uz": "", "position": 1}
        fields |= {"text_en": "", "options_en": "", "explanation_en": ""}
        return {
            **{"title_uz": "Yangi test", "title_en": "", "summary_uz": "", "summary_en": "", "slug": "", "published": "on"},
            **{"published_at_0": "2026-01-01", "published_at_1": "10:00:00"},
            **{"questions-TOTAL_FORMS": 1, "questions-INITIAL_FORMS": 0},
            **{prefix + name: value for name, value in fields.items()},
        }

    def test_a_quiz_and_its_questions_are_saved_on_one_page(self):
        url = reverse("admin:quizzes_quiz_add")
        self.assertContains(self.client.get(url), "Har qatorga bitta javob")
        self.assertContains(self.client.post(url, self.form("a\nb")), "javobning boshiga *")
        self.assertFalse(Quiz.objects.exists())
        self.assertRedirects(self.client.post(url, self.form("a\n*b")), reverse("admin:quizzes_quiz_changelist"))
        saved = Quiz.objects.get()
        self.assertEqual((saved.path, saved.questions.get().correct), ("/quizzes/yangi-test", 1))
        self.assertContains(self.client.get(reverse("admin:quizzes_quiz_changelist")), "Yangi test")
        self.assertContains(self.client.get(reverse("admin:quizzes_quiz_change", args=[saved.pk])), "?preview=")
