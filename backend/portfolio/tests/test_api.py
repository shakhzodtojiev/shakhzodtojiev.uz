from django.core.cache import cache
from django.test import TestCase
from rest_framework.test import APIClient

from portfolio.models import Message, Profile, Project


class SiteTests(TestCase):
    def test_first_content_is_loaded_without_projects(self):
        data = self.client.get("/api/v1/site/").json()
        self.assertEqual(data["profile"]["name"], "Shakhzod Tojiev")
        self.assertEqual(data["projects"], [])
        self.assertTrue(Project.objects.filter(name="huawei-neteco-api").exists())
        self.assertTrue(data["links"])

    def test_english_falls_back_to_uzbek(self):
        Profile.objects.update(title_en="", intro_en="Hello")
        profile = Profile.objects.get()
        data = self.client.get("/api/v1/site/?lang=en").json()["profile"]
        self.assertEqual(data["title"], profile.title_uz)
        self.assertEqual(data["intro"], "Hello")

    def test_unknown_language_is_uzbek(self):
        data = self.client.get("/api/v1/site/?lang=xx").json()["profile"]
        self.assertEqual(data["intro"], Profile.objects.get().intro_uz)

    def test_only_published_projects_are_returned(self):
        Project.objects.filter(name="huawei-neteco-api").update(published=True)
        names = [p["name"] for p in self.client.get("/api/v1/site/").json()["projects"]]
        self.assertEqual(names, ["huawei-neteco-api"])

    def test_health(self):
        self.assertEqual(self.client.get("/api/v1/health/").json(), {"status": "ok"})


class MessageTests(TestCase):
    payload = {"name": "Ali", "contact": "@ali", "text": "Salom"}

    def setUp(self):
        cache.clear()
        self.client = APIClient()

    def send(self, ip="203.0.113.1", **changes):
        return self.client.post(
            "/api/v1/messages/",
            {**self.payload, **changes},
            format="json",
            headers={"X-Forwarded-For": ip},
        )

    def test_message_is_saved(self):
        self.assertEqual(self.send().status_code, 201)
        message = Message.objects.get()
        self.assertEqual((message.name, message.is_read), ("Ali", False))

    def test_empty_text_is_rejected(self):
        self.assertEqual(self.send(text="  ").status_code, 400)
        self.assertFalse(Message.objects.exists())

    def test_sixth_message_in_an_hour_is_refused_for_that_address_only(self):
        for _ in range(5):
            self.assertEqual(self.send().status_code, 201)
        self.assertEqual(self.send().status_code, 429)
        self.assertEqual(self.send(ip="203.0.113.2").status_code, 201)
