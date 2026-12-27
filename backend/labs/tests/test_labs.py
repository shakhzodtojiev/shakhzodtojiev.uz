from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from courses.tests.test_courses import article, course
from labs.models import Lab


def lab(post, **fields):
    return Lab.objects.create(
        **{
            "post": post,
            "title_uz": "Ikkiga ko'paytiring",
            "text_uz": "Vazifa",
            "code": "fn double(n: i32) -> i32 { n }",
            "checks": "double(4) => 8",
            "solution": "fn double(n: i32) -> i32 { n * 2 }",
            **fields,
        }
    )


class LabTests(TestCase):
    def get(self, path):
        response = self.client.get(f"/api/v1/{path}")
        self.assertEqual(response.status_code, 200)
        return response.json()

    def test_article_gives_its_exercises_in_order(self):
        post = article("Dars", title_en="Lesson", body_en="Text")
        lab(post, position=2, title_uz="Ikkinchi")
        lab(
            post,
            position=1,
            title_en="Double it",
            text_en="Task",
            checks='double(4) => 8\n\ngreet("Ali") => "Salom"\n',
        )
        first, second = self.get(f"posts/{post.slug}/?lang=en")["labs"]
        self.assertEqual((first["title"], first["lang"]), ("Double it", "en"))
        self.assertEqual((second["title"], second["lang"]), ("Ikkinchi", "uz"))
        self.assertEqual(first["checks"][0], ["double(4)", "8"])
        self.assertEqual(len(first["checks"]), 2)

    def test_article_without_exercises(self):
        self.assertEqual(self.get(f"posts/{article('Dars').slug}/")["labs"], [])

    def test_course_counts_the_exercises_of_each_lesson(self):
        first, second = article("Birinchi"), article("Ikkinchi")
        lab(first), lab(first)
        item = course(first, second)
        self.assertEqual([lesson["labs"] for lesson in self.get(f"courses/{item.slug}/")["lessons"]], [2, 0])

    def test_needs_either_checks_or_an_output(self):
        post = article("Dars")
        for wrong in ({"checks": ""}, {"output": "8"}, {"checks": "double(4) = 8"}, {"checks": " => 8"}):
            with self.subTest(wrong), self.assertRaises(ValidationError):
                lab(post, **wrong).full_clean()
        lab(post, checks="", output="Salom").full_clean()

    def test_exercises_go_away_with_the_article(self):
        post = article("Dars")
        lab(post)
        post.delete()
        self.assertFalse(Lab.objects.exists())

    def test_admin_pages_open(self):
        self.client.force_login(User.objects.create_superuser("admin"))
        item = lab(article("Dars"))
        for url in (reverse("admin:labs_lab_changelist"), reverse("admin:labs_lab_change", args=[item.pk])):
            self.assertEqual(self.client.get(url).status_code, 200)
