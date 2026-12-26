import tempfile
from datetime import timedelta
from io import BytesIO

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from PIL import Image as Pillow

from comments.models import Comment
from portfolio.models import Discussion, Image, Post, Project, Topic


def post(title="Bulut haqida", topic=None, **fields):
    item = Post.objects.create(**{"title_uz": title, "body_uz": "Matn", "published": True, **fields})
    if topic:
        item.topics.add(Topic.objects.get(slug=topic))
    return item


def picture(width=3000, height=1000, kind="JPEG"):
    out = BytesIO()
    image = Pillow.new("RGB", (width, height), "navy")
    exif = image.getexif()
    exif[0x010F] = "Kamera"
    image.save(out, kind, exif=exif)
    return SimpleUploadedFile("Mening rasmim.JPG", out.getvalue(), "image/jpeg")


class PostTests(TestCase):
    def slugs(self, query="kind=article"):
        return [p["slug"] for p in self.client.get(f"/api/v1/posts/?{query}").json()["items"]]

    def test_nothing_is_published_at_first(self):
        site = self.client.get("/api/v1/site/").json()
        self.assertEqual((site["articles"], site["news"], site["projects"], site["topics"]), ([], [], [], []))
        self.assertEqual(len(site["fields"]), 5)
        self.assertTrue(Post.objects.filter(slug="namuna", published=False).exists())

    def test_slug_comes_from_the_title_and_stays_unique(self):
        first, second = post("O‘zimning bulutim"), post("O‘zimning bulutim")
        self.assertEqual((first.slug, second.slug), ("ozimning-bulutim", "ozimning-bulutim-2"))
        first.title_uz = "Boshqa"
        first.save()
        self.assertEqual(first.slug, "ozimning-bulutim")

    def test_translated_post_gets_an_english_slug(self):
        self.assertEqual(post("Birinchi konteyner", title_en="First Docker container").slug, "first-docker-container")

    def test_draft_and_future_posts_are_hidden(self):
        draft = post("Qoralama", published=False)
        later = post("Ertaga", published_at=timezone.now() + timedelta(days=1))
        self.assertEqual(self.slugs(), [])
        for item in (draft, later):
            self.assertEqual(self.client.get(f"/api/v1/posts/{item.slug}/").status_code, 404)

    def test_draft_opens_only_with_its_own_preview_link(self):
        draft, other = post("Qoralama", published=False), post("Boshqa", published=False)
        url = f"/api/v1/posts/{draft.slug}/?preview="
        self.assertTrue(self.client.get(url + draft.preview_token()).json()["draft"])
        self.assertEqual(self.client.get(url + other.preview_token()).status_code, 404)
        self.assertEqual(self.client.get(url + "yolg'on").status_code, 404)

    def test_kinds_and_topics_are_separate(self):
        post("Bulut", topic="cloud")
        post("Django", topic="backend")
        post("Xabar", topic="cloud", kind="news")
        self.assertEqual(self.slugs(), ["django", "bulut"])
        self.assertEqual(self.slugs("kind=news"), ["xabar"])
        self.assertEqual(self.slugs("kind=article&topic=cloud"), ["bulut"])
        site = self.client.get("/api/v1/site/?topic=backend").json()
        self.assertEqual(([p["slug"] for p in site["articles"]], site["news"]), (["django"], []))
        self.assertEqual([t["slug"] for t in site["topics"]], ["backend", "cloud"])

    def test_projects_follow_the_topic(self):
        project = Project.objects.get(name="tas-ix")
        project.topics.add(Topic.objects.get(slug="cloud"))
        Project.objects.filter(pk=project.pk).update(published=True)
        for topic, names in (("cloud", ["tas-ix"]), ("ai", [])):
            data = self.client.get(f"/api/v1/site/?topic={topic}").json()
            self.assertEqual([p["name"] for p in data["projects"]], names)

    def test_missing_translation_is_marked_as_uzbek(self):
        post("Faqat o‘zbekcha")
        post("Ikkalasi", title_en="Both", body_en="Text")
        items = self.client.get("/api/v1/posts/?kind=article&lang=en").json()["items"]
        self.assertEqual([(p["title"], p["lang"]) for p in items], [("Both", "en"), ("Faqat o‘zbekcha", "uz")])

    def test_pages(self):
        for number in range(13):
            post(f"Maqola {number}")
        page = self.client.get("/api/v1/posts/?kind=article&page=2").json()
        self.assertEqual((len(page["items"]), page["page"], page["pages"]), (1, 2, 2))
        self.assertEqual(self.client.get("/api/v1/posts/?kind=article&page=abc").json()["page"], 1)

    def test_reading_time(self):
        self.assertEqual(post(body_uz="so‘z " * 400).minutes("uz"), 3)


class DiscussionTests(TestCase):
    def setUp(self):
        self.ali = User.objects.create_user("ali", password="tog-shamoli-42")

    def topic(self, title, **fields):
        return Discussion.objects.create(**{"title_uz": title, "body_uz": "Matn", "published": True, **fields})

    def items(self, query=""):
        return self.client.get(f"/api/v1/posts/?kind=discussion{query}").json()["items"]

    def test_topics_have_their_own_list(self):
        post("Maqola")
        topic = self.topic("Qaysi bulut yaxshi?")
        self.topic("Qoralama", published=False)
        self.assertEqual((topic.kind, topic.path), ("discussion", "/community/qaysi-bulut-yaxshi"))
        self.assertEqual([item["slug"] for item in self.items()], [topic.slug])
        site = self.client.get("/api/v1/site/").json()
        self.assertEqual([item["slug"] for item in site["discussions"]], [topic.slug])
        self.assertEqual([item["slug"] for item in site["articles"]], ["maqola"])

    def test_most_recently_active_topic_comes_first(self):
        now = timezone.now()
        old = self.topic("Eski", published_at=now - timedelta(days=9))
        self.topic("Yangi", published_at=now - timedelta(days=1))
        self.assertEqual([item["slug"] for item in self.items()], ["yangi", "eski"])
        first = Comment.objects.create(post=old, user=self.ali, text="fikr")
        Comment.objects.create(post=old, user=self.ali, text="javob", parent=first)
        self.assertEqual([(item["slug"], item["comments"]) for item in self.items()], [("eski", 2), ("yangi", 0)])

    def test_hidden_comments_do_not_count(self):
        old = self.topic("Eski", published_at=timezone.now() - timedelta(days=9))
        self.topic("Yangi", published_at=timezone.now() - timedelta(days=1))
        Comment.objects.create(post=old, user=self.ali, text="reklama", hidden=True)
        self.assertEqual([(item["slug"], item["comments"]) for item in self.items()], [("yangi", 0), ("eski", 0)])

    def test_topics_follow_the_filter(self):
        self.topic("Bulut").topics.add(Topic.objects.get(slug="cloud"))
        self.topic("Boshqa")
        self.assertEqual([item["slug"] for item in self.items("&topic=cloud")], ["bulut"])

    def test_owner_opens_one_in_the_admin_panel(self):
        self.client.force_login(User.objects.create_superuser("admin", password="tog-shamoli-42"))
        article = post("Maqola")
        fields = {"title_uz": "Savol", "body_uz": "Matn", "published": "on", "comments_open": "on"}
        when = {"published_at_0": "2026-12-25", "published_at_1": "08:00:00"}
        answer = self.client.post(reverse("admin:portfolio_discussion_add"), fields | when)
        self.assertEqual(answer.status_code, 302, answer.content.decode()[-3000:])
        topic = Post.objects.get(slug="savol")
        self.assertEqual(topic.kind, "discussion")
        talks, posts = reverse("admin:portfolio_discussion_changelist"), reverse("admin:portfolio_post_changelist")
        self.assertContains(self.client.get(talks), "Savol")
        self.assertNotContains(self.client.get(talks), ">Maqola</a>")
        self.assertNotContains(self.client.get(posts), "Savol")
        page = self.client.get(reverse("admin:portfolio_discussion_change", args=[topic.pk]))
        self.assertContains(page, "/community/savol?preview=")
        self.assertNotContains(self.client.get(reverse("admin:portfolio_post_change", args=[article.pk])), "Hamjamiyat mavzusi")


class ImageTests(TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        settings = override_settings(MEDIA_ROOT=folder.name)
        settings.enable()
        self.addCleanup(settings.disable)

    def test_upload_is_shrunk_cleaned_and_served(self):
        image = Image.objects.create(title="Shkaf", cover=picture())
        self.assertEqual((image.cover_width, image.cover_height), (1600, 533))
        self.assertRegex(image.markdown, r"^!\[Shkaf\]\(/media/[0-9a-f]{32}\.webp\)$")
        with Pillow.open(image.cover.path) as saved:
            self.assertEqual((saved.format, len(saved.getexif())), ("WEBP", 0))
        response = self.client.get(f"/media/{image.cover.name}")
        self.assertEqual((response.status_code, response["Content-Type"]), (200, "image/webp"))
        self.assertIn("immutable", response["Cache-Control"])
        response.close()

    def test_saving_again_keeps_the_same_file(self):
        item = post(cover=picture(400, 300))
        name = item.cover.name
        item = Post.objects.get(pk=item.pk)
        item.title_uz = "Yangi sarlavha"
        item.save()
        self.assertEqual((item.cover.name, item.cover_width), (name, 400))
        item.cover = ""
        item.save()
        self.assertIsNone(Post.objects.get(pk=item.pk).cover_width)

    def test_animated_picture_keeps_moving(self):
        out = BytesIO()
        frames = [Pillow.new("RGB", (40, 20), color) for color in ("red", "blue")]
        frames[0].save(out, "GIF", save_all=True, append_images=frames[1:])
        image = Image.objects.create(title="Harakat", cover=SimpleUploadedFile("a.gif", out.getvalue(), "image/gif"))
        self.assertEqual((image.cover_width, image.cover.name[-4:]), (40, ".gif"))
        with Pillow.open(image.cover.path) as saved:
            self.assertEqual(saved.n_frames, 2)

    def test_files_outside_the_folder_are_not_served(self):
        self.assertEqual(self.client.get("/media/..%2f..%2fetc%2fpasswd").status_code, 404)

    def test_admin_pages_open_and_save(self):
        self.client.force_login(User.objects.create_superuser("ega", password="x"))
        for model in ("post", "project", "topic", "image", "profile", "message", "link"):
            self.assertEqual(self.client.get(reverse(f"admin:portfolio_{model}_changelist")).status_code, 200)
        self.assertEqual(self.client.get(reverse("admin:portfolio_profile_change", args=[1])).status_code, 200)
        form = {"title_uz": "Admindan", "kind": "news", "body_uz": "Matn", "cover": picture(500, 500)}
        form |= {"published_at_0": "2026-12-24", "published_at_1": "10:00:00", "published": "on"}
        self.assertEqual(self.client.post(reverse("admin:portfolio_post_add"), form).status_code, 302)
        item = Post.objects.get(slug="admindan")
        self.assertEqual((item.published, item.cover_width), (True, 500))
        page = self.client.get(reverse("admin:portfolio_post_change", args=[item.pk]))
        self.assertContains(page, "/news/admindan?preview=")
        bad = SimpleUploadedFile("a.svg", b"<svg onload='alert(1)'/>", "image/svg+xml")
        page = self.client.post(reverse("admin:portfolio_image_add"), {"title": "Yomon", "cover": bad})
        self.assertEqual((page.status_code, Image.objects.count()), (200, 0))
