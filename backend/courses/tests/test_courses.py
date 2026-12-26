from datetime import timedelta

from django.contrib.auth.models import User
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from courses.models import Course, Lesson
from portfolio.models import Post, Topic
from quizzes.models import Question, Quiz


def article(title, **fields):
    return Post.objects.create(**{"title_uz": title, "body_uz": "Matn", "published": True, **fields})


def quiz(title, **fields):
    item = Quiz.objects.create(**{"title_uz": title, "published": True, **fields})
    Question.objects.create(quiz=item, text_uz="2 + 2 nechchi?", options_uz="3\n*4")
    return item


def course(*posts, title="Docker noldan", **fields):
    """The lessons are added in the order given."""
    item = Course.objects.create(**{"title_uz": title, "published": True, **fields})
    for position, post in enumerate(posts):
        Lesson.objects.create(course=item, post=post, position=position)
    return item


def slugs(items):
    return [item["slug"] for item in items]


class CourseTests(TestCase):
    def setUp(self):
        cache.clear()

    def get(self, path, status=200):
        response = self.client.get(f"/api/v1/{path}")
        self.assertEqual(response.status_code, status)
        return response.json()

    def test_drafts_future_and_empty_courses_are_hidden(self):
        shown = course(article("Birinchi"))
        hidden = [
            course(article("Ikkinchi"), title="Qoralama", published=False),
            course(article("Uchinchi"), title="Ertaga", published_at=timezone.now() + timedelta(days=1)),
            course(title="Darssiz"),
            course(article("Yashirin", published=False), title="Darsi chiqmagan"),
        ]
        self.assertEqual(slugs(self.get("courses/")["items"]), [shown.slug])
        self.assertEqual(slugs(self.get("site/")["courses"]), [shown.slug])
        for item in hidden:
            self.get(f"courses/{item.slug}/", 404)

    def test_lessons_come_in_order_without_hidden_ones(self):
        first, draft, last = article("Birinchi"), article("Qoralama", published=False), article("Oxirgi")
        item = course(first, draft, last)
        Lesson.objects.filter(post=last).update(position=0)
        Lesson.objects.filter(post=first).update(position=1)
        data = self.get(f"courses/{item.slug}/")
        self.assertEqual(slugs(data["lessons"]), [last.slug, first.slug])
        self.assertFalse(data["draft"])
        self.assertEqual(self.get("courses/")["items"][0]["lessons"], 2)

    def test_preview_link_shows_the_whole_draft(self):
        item = course(article("Birinchi"), article("Qoralama", published=False), published=False)
        data = self.get(f"courses/{item.slug}/?preview={item.preview_token()}")
        self.assertTrue(data["draft"])
        self.assertEqual([lesson["draft"] for lesson in data["lessons"]], [False, True])
        self.get(f"courses/{item.slug}/?preview={article('Boshqa').preview_token()}", 404)

    def test_article_knows_its_place(self):
        posts = [article(title) for title in ("Birinchi", "Ikkinchi", "Uchinchi")]
        item = course(*posts, quiz=quiz("Yakuniy"))
        Lesson.objects.filter(post=posts[1]).update(quiz=quiz("Ikkinchi dars testi"))
        first, second, third = (self.get(f"posts/{post.slug}/")["lesson"] for post in posts)

        self.assertEqual((second["number"], second["total"]), (2, 3))
        self.assertEqual(second["course"]["slug"], item.slug)
        self.assertEqual((second["previous"]["slug"], second["next"]["slug"]), ("birinchi", "uchinchi"))
        self.assertEqual(second["quiz"]["slug"], "ikkinchi-dars-testi")
        self.assertIsNone(first["previous"])
        self.assertIsNone(first["quiz"])
        self.assertIsNone(third["next"])
        self.assertEqual([lesson["final"] and lesson["final"]["slug"] for lesson in (first, second, third)], [None, None, "yakuniy"])

    def test_hidden_lessons_are_skipped_on_the_way(self):
        posts = [article("Birinchi"), article("Ikkinchi", published=False), article("Uchinchi")]
        course(*posts)
        lesson = self.get(f"posts/{posts[0].slug}/")["lesson"]
        self.assertEqual((lesson["next"]["slug"], lesson["total"]), ("uchinchi", 2))
        draft = self.get(f"posts/{posts[1].slug}/?preview={posts[1].preview_token()}")
        self.assertIsNone(draft["lesson"])

    def test_hidden_course_or_quiz_isnt_given_away(self):
        post = article("Birinchi")
        item = course(post, quiz=quiz("Yakuniy", published=False))
        Lesson.objects.filter(post=post).update(quiz=quiz("Qoralama test", published=False))
        lesson = self.get(f"posts/{post.slug}/")["lesson"]
        self.assertEqual((lesson["quiz"], lesson["final"]), (None, None))
        data = self.get(f"courses/{item.slug}/")
        self.assertEqual((data["quiz"], data["lessons"][0]["quiz"]), (None, None))

        Course.objects.update(published=False)
        self.assertIsNone(self.get(f"posts/{post.slug}/")["lesson"])

    def test_quiz_leads_back_to_its_lesson(self):
        posts, test = [article("Birinchi"), article("Ikkinchi")], quiz("Dars testi")
        course(*posts)
        self.assertIsNone(self.get(f"quizzes/{test.slug}/")["lesson"])
        Lesson.objects.filter(post=posts[0]).update(quiz=test)
        lesson = self.get(f"quizzes/{test.slug}/")["lesson"]
        self.assertEqual((lesson["article"]["slug"], lesson["next"]["slug"]), ("birinchi", "ikkinchi"))

    def test_english_side(self):
        item = course(article("Birinchi", title_en="First", body_en="Text"), article("Ikkinchi"), title_en="Docker from zero")
        data = self.get(f"courses/{item.slug}/?lang=en")
        self.assertEqual((data["title"], data["lang"]), ("Docker from zero", "en"))
        self.assertEqual([(lesson["title"], lesson["lang"]) for lesson in data["lessons"]], [("First", "en"), ("Ikkinchi", "uz")])

    def test_topics_filter_courses(self):
        cloud, backend = course(article("Birinchi"), title="Bulut"), course(article("Ikkinchi"), title="Django")
        cloud.topics.add(Topic.objects.get(slug="cloud"))
        backend.topics.add(Topic.objects.get(slug="backend"))
        site = self.get("site/?topic=cloud")
        self.assertEqual(slugs(site["courses"]), ["bulut"])
        self.assertEqual(site["courses"][0]["lessons"], 1)
        self.assertEqual({topic["slug"] for topic in site["topics"]}, {"cloud", "backend"})

    def test_only_articles_become_lessons(self):
        news = article("Yangilik", kind=Post.Kind.NEWS)
        with self.assertRaises(ValidationError):
            Lesson(course=course(), post=news).full_clean()

    def test_deleting_a_quiz_or_a_course_keeps_the_article(self):
        post, test = article("Birinchi"), quiz("Dars testi")
        item = course(post, quiz=quiz("Yakuniy"))
        Lesson.objects.update(quiz=test)
        Quiz.objects.all().delete()
        self.assertIsNone(Lesson.objects.get().quiz_id)
        item.delete()
        self.assertFalse(Lesson.objects.exists())
        self.assertTrue(Post.objects.filter(pk=post.pk).exists())

    def test_deleting_an_article_takes_it_out_of_the_course(self):
        first, second = article("Birinchi"), article("Ikkinchi")
        item = course(first, second)
        first.delete()
        self.assertEqual(slugs(self.get(f"courses/{item.slug}/")["lessons"]), [second.slug])


class CourseAdminTests(TestCase):
    def setUp(self):
        self.client.force_login(User.objects.create_superuser("egasi", password="tog-shamoli-42"))

    def test_owner_makes_a_course_on_one_page(self):
        post, test = article("Birinchi"), quiz("Dars testi")
        self.assertEqual(self.client.get(reverse("admin:courses_course_add")).status_code, 200)
        now = timezone.localtime()
        response = self.client.post(
            reverse("admin:courses_course_add"),
            {
                **{"published": "on", "title_uz": "Docker noldan", "quiz": ""},
                **{"published_at_0": now.strftime("%Y-%m-%d"), "published_at_1": now.strftime("%H:%M:%S")},
                **{"lessons-TOTAL_FORMS": 1, "lessons-INITIAL_FORMS": 0},
                **{"lessons-0-position": 0, "lessons-0-post": post.pk, "lessons-0-quiz": test.pk},
            },
        )
        self.assertEqual(response.status_code, 302)
        item = Course.objects.get()
        self.assertEqual((item.slug, item.lessons.get().quiz), ("docker-noldan", test))
        page = self.client.get(reverse("admin:courses_course_change", args=[item.pk]))
        self.assertContains(page, "/lessons/docker-noldan?preview=")
        self.assertContains(self.client.get(reverse("admin:courses_course_changelist")), "Docker noldan")

    def test_search_box_offers_articles_only(self):
        article("Docker maqola"), article("Docker yangilik", kind=Post.Kind.NEWS)
        found = self.client.get(
            reverse("admin:autocomplete"),
            {"term": "Docker", "app_label": "courses", "model_name": "lesson", "field_name": "post"},
        )
        titles = [item["text"] for item in found.json()["results"]]
        self.assertIn("Docker maqola", titles)
        self.assertNotIn("Docker yangilik", titles)
