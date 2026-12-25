from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth.models import Permission, User
from django.core.cache import cache
from django.db import connection
from django.urls import reverse
from django.utils import timezone

from accounts.models import Member
from accounts.tests.base import PASSWORD, ApiTest, picture
from comments.models import Comment
from portfolio.models import Post, Profile

LIST = "admin:comments_comment_changelist"


class CommentTest(ApiTest):
    def setUp(self):
        super().setUp()
        self.ali, self.key = self.member("ali", email="ali@example.com")
        self.vali, self.other = self.member("vali", name="Vali")
        self.post = self.article("bulut")

    def article(self, slug, **fields):
        return Post.objects.create(**{"title_uz": slug, "slug": slug, "body_uz": "Matn", "published": True, **fields})

    def write(self, text="Zo'r maqola", key=None, parent=None, slug="bulut"):
        data = {"text": text} | ({"parent": str(parent)} if parent else {})
        return self.call("post", f"posts/{slug}/comments/", data, key=key or self.key)

    def add(self, text="Zo'r maqola", **kwargs):
        response = self.write(text, **kwargs)
        self.assertEqual(response.status_code, 201, response.content)
        return Comment.objects.order_by("pk").last()

    def read(self, key=None, slug="bulut"):
        return self.call("get", f"posts/{slug}/comments/", key=key).json()


class ReadingTests(CommentTest):
    def test_empty(self):
        self.assertEqual(self.read(), {"open": True, "count": 0, "threads": [], "page": 1, "pages": 1})

    def test_newest_thread_first_and_replies_in_order(self):
        first = self.add("birinchi")
        self.add("ikkinchi", key=self.other)
        self.add("javob bir", key=self.other, parent=first.pk)
        self.add("javob ikki", parent=first.pk)
        data = self.read()
        self.assertEqual(data["count"], 4)
        self.assertEqual([t["text"] for t in data["threads"]], ["ikkinchi", "birinchi"])
        self.assertEqual([r["text"] for r in data["threads"][1]["replies"]], ["javob bir", "javob ikki"])

    def test_author_card(self):
        self.call("put", "me/avatar/", {"avatar": picture()}, key=self.key, format="multipart")
        self.add()
        author = self.read()["threads"][0]["author"]
        self.assertRegex(author.pop("avatar"), r"^/media/[0-9a-f]+\.webp$")
        self.assertEqual(author, {"name": "Ali Valiyev", "username": "ali", "owner": False})

    def test_private_things_stay_private(self):
        Member.objects.filter(user=self.ali).update(public=False)
        self.add()
        body = self.call("get", "posts/bulut/comments/").content.decode()
        self.assertIsNone(self.read()["threads"][0]["author"]["username"])
        self.assertNotIn("ali@example.com", body)
        self.assertNotIn('"ali"', body)

    def test_login_never_stands_in_for_a_missing_name(self):
        Member.objects.filter(user=self.ali).update(public=False, name="Ali")
        self.add()
        self.assertIsNone(self.read()["threads"][0]["author"]["name"])
        self.assertIsNone(self.call("get", "me/", key=self.key).json()["shown_name"])
        User.objects.filter(pk=self.ali.pk).update(is_superuser=True)
        self.assertEqual(self.read()["threads"][0]["author"]["name"], Profile.objects.get().name)

    def test_pages(self):
        users = {"post": self.post, "user": self.ali}
        roots = [Comment.objects.create(**users, text=f"izoh {n}") for n in range(25)]
        reply = Comment.objects.create(**users, text="javob", parent=roots[2])
        roots[1].remove()

        def page(query):
            data = self.call("get", f"posts/bulut/comments/?{query}").json()
            return data["page"], data["pages"], [t["text"] for t in data["threads"]]

        self.assertEqual(page("")[2], [f"izoh {n}" for n in range(24, 4, -1)])
        last = (2, 2, ["izoh 4", "izoh 3", "izoh 2", "izoh 0"])
        for query in ("page=2", "page=99", f"with={roots[4].pk}", f"with={reply.pk}"):
            self.assertEqual(page(query), last)
        for query in ("page=x", "with=x", f"with={roots[5].pk}", "with=" + "9" * 40):
            self.assertEqual(page(query)[0], 1)

    def test_what_each_person_may_do(self):
        self.add()
        User.objects.create_superuser("ega", "", PASSWORD)
        owner = self.call("post", "login/", {"login": "ega", "password": PASSWORD}).json()["key"]
        for key, mine, can_hide in ((None, False, False), (self.key, True, False), (self.other, False, False), (owner, False, True)):
            item = self.read(key)["threads"][0]
            self.assertEqual((item["mine"], item["can_hide"]), (mine, can_hide))

    def test_only_visible_articles_have_comments(self):
        self.article("qoralama", published=False)
        self.article("ertaga", published_at=timezone.now() + timedelta(days=1))
        self.article("yangilik", kind="news")
        for slug in ("qoralama", "ertaga", "yangilik", "yoq"):
            self.assertEqual(self.call("get", f"posts/{slug}/comments/").status_code, 404)
            self.assertEqual(self.write(slug=slug).status_code, 404)

    def test_community_topics_have_comments(self):
        self.article("savol", kind="discussion")
        comment = self.add(slug="savol")
        self.assertEqual(self.read(slug="savol")["count"], 1)
        self.client.force_login(User.objects.create_superuser("boss", password=PASSWORD))
        page = self.client.get(reverse("admin:comments_comment_change", args=[comment.pk]))
        self.assertContains(page, f"/community/savol?comment={comment.pk}")

    def test_reading_is_never_throttled(self):
        full = {"allow_request": lambda *args: False, "wait": lambda self: 60}
        with patch.multiple("accounts.api.ScopedRateThrottle", **full):
            self.assertEqual(self.call("get", "posts/bulut/comments/").status_code, 200)
            self.assertEqual(self.write().status_code, 429)

    def test_number_of_queries_does_not_grow(self):
        first = self.add("bir")
        for number in range(5):
            self.add(f"javob {number}", key=self.other, parent=first.pk)
        with self.assertNumQueries(5):
            self.read()


class WritingTests(CommentTest):
    def test_only_members_write(self):
        self.assertEqual(self.call("post", "posts/bulut/comments/", {"text": "salom"}).status_code, 401)
        self.assertEqual(self.write(key="xato-kalit").status_code, 401)
        self.assertFalse(Comment.objects.exists())

    def test_bad_text(self):
        for text in ("", "  \n ", "\u200b\u200b", "\0", None, 5, ["a"]):
            response = self.call("post", "posts/bulut/comments/", {"text": text}, key=self.key)
            self.assertRefused(response, text="blank")
        self.assertRefused(self.write("a" * 2001), text="max_length")

    def test_line_breaks_count_as_one_and_do_not_pile_up(self):
        self.assertEqual(self.add("a\r\n" * 999 + "aa").text.count("\r"), 0)
        self.assertEqual(self.add("bir\r\n\r\n\r\n\r\nikki").text, "bir\n\nikki")

    def test_html_is_kept_as_text(self):
        self.add("<script>alert(1)</script>")
        self.assertEqual(self.read()["threads"][0]["text"], "<script>alert(1)</script>")

    def test_same_comment_sent_twice_is_written_once(self):
        self.add("salom")
        self.assertEqual(self.write("salom").status_code, 201)
        self.assertEqual(Comment.objects.count(), 1)
        self.add("salom", key=self.other)
        self.assertEqual(Comment.objects.count(), 2)

    def test_replies_go_one_level_deep(self):
        root = self.add()
        reply = self.add("javob", parent=root.pk)
        elsewhere = Comment.objects.create(post=self.article("boshqa"), user=self.ali, text="boshqa joyda")
        for parent in (reply.pk, elsewhere.pk, 999999, "9" * 40, "abc", "-1"):
            self.assertRefused(self.write("yana", parent=parent), form="gone")

    def test_replies_are_limited(self):
        root = self.add()
        with patch.object(Comment, "REPLIES", 2):
            self.add("bir", parent=root.pk)
            self.add("ikki", parent=root.pk)
            self.assertRefused(self.write("uch", parent=root.pk), form="full")

    def test_no_reply_to_a_hidden_comment(self):
        root = self.add()
        Comment.objects.update(hidden=True)
        self.assertRefused(self.write("javob", parent=root.pk), form="gone")

    def test_closed_article_keeps_old_comments(self):
        self.add()
        Post.objects.filter(pk=self.post.pk).update(comments_open=False)
        self.assertRefused(self.write("yana"), form="closed")
        data = self.read()
        self.assertEqual((data["open"], data["count"]), (False, 1))

    def test_limit_per_person(self):
        with patch("accounts.api.ScopedRateThrottle.THROTTLE_RATES", {"comments": "2/hour"}):
            cache.clear()
            codes = [self.write(f"izoh {n}").status_code for n in range(3)]
            self.assertEqual(codes, [201, 201, 429])
            self.assertEqual(self.write("salom", key=self.other).status_code, 201)


class ChangingTests(CommentTest):
    def change(self, comment, text, key=None):
        return self.call("patch", f"comments/{comment.pk}/", {"text": text}, key=key or self.key)

    def drop(self, comment, key=None):
        return self.call("delete", f"comments/{comment.pk}/", key=key or self.key)

    def test_edit(self):
        comment = self.add()
        self.assertEqual(self.change(comment, "Zo'r maqola").status_code, 204)
        self.assertFalse(self.read()["threads"][0]["edited"])
        self.assertEqual(self.change(comment, "Yaxshi maqola").status_code, 204)
        item = self.read()["threads"][0]
        self.assertEqual((item["text"], item["edited"]), ("Yaxshi maqola", True))
        self.assertRefused(self.change(comment, " "), text="blank")

    def test_strangers_change_nothing(self):
        comment = self.add()
        self.assertEqual(self.change(comment, "boshqa", key=self.other).status_code, 404)
        self.assertEqual(self.drop(comment, key=self.other).status_code, 404)
        self.assertEqual(self.call("delete", f"comments/{comment.pk}/").status_code, 401)
        comment.refresh_from_db()
        self.assertEqual((comment.text, comment.hidden), ("Zo'r maqola", False))

    def test_delete(self):
        comment = self.add()
        self.assertEqual(self.drop(comment).status_code, 204)
        self.assertFalse(Comment.objects.exists())
        self.assertEqual(self.drop(comment).status_code, 404)

    def test_deleted_comment_leaves_replies_but_no_words(self):
        root = self.add("sirli gap")
        self.add("javob", key=self.other, parent=root.pk)
        self.assertEqual(self.drop(root).status_code, 204)
        thread = self.read()["threads"][0]
        self.assertEqual((thread["author"], thread["text"], len(thread["replies"])), (None, None, 1))
        self.assertFalse(Comment.objects.filter(text="sirli gap").exists())
        self.assertEqual(self.change(root, "qaytdim").status_code, 404)
        self.drop(Comment.objects.get(text="javob"), key=self.other)
        self.assertEqual(self.read(), {"open": True, "count": 0, "threads": [], "page": 1, "pages": 1})

    def test_hidden_comment_cannot_be_brought_back_by_its_author(self):
        comment = self.add()
        Comment.objects.update(hidden=True)
        self.assertEqual(self.change(comment, "yangi matn").status_code, 404)
        self.assertEqual(self.read(self.key)["threads"], [])

    def test_moderator_hides_from_the_site(self):
        self.vali.user_permissions.add(Permission.objects.get(codename="change_comment"))
        comment = self.add()
        # The permission is still there, but the person is no longer staff.
        self.assertEqual(self.drop(comment, key=self.other).status_code, 404)
        User.objects.filter(pk=self.vali.pk).update(is_staff=True)
        self.assertEqual(self.change(comment, "boshqa", key=self.other).status_code, 404)
        self.assertEqual(self.drop(comment, key=self.other).status_code, 204)
        comment.refresh_from_db()
        self.assertEqual((comment.text, comment.hidden), ("Zo'r maqola", True))

    def test_blocked_member_disappears_and_comes_back(self):
        root = self.add("ali yozdi")
        self.add("vali yozdi", key=self.other, parent=root.pk)
        User.objects.filter(pk=self.ali.pk).update(is_active=False)
        data = self.read()
        self.assertEqual((data["count"], data["threads"][0]["text"]), (1, None))
        User.objects.filter(pk=self.ali.pk).update(is_active=True)
        self.assertEqual(self.read()["count"], 2)

    def test_removed_account_takes_its_comments(self):
        root = self.add("ali yozdi")
        self.add("ali yana yozdi")
        self.add("ali o'ziga javob yozdi", parent=root.pk)
        self.add("vali yozdi", key=self.other, parent=root.pk)
        response = self.call("post", "me/remove/", {"current": PASSWORD}, key=self.key)
        self.assertEqual(response.status_code, 204, response.content)
        self.assertEqual(sorted(Comment.objects.values_list("text", flat=True)), ["", "vali yozdi"])
        thread = self.read()["threads"][0]
        self.assertEqual((thread["author"], [r["text"] for r in thread["replies"]]), (None, ["vali yozdi"]))


class AdminTests(CommentTest):
    def setUp(self):
        super().setUp()
        self.comment = self.add("Reklama matni")
        self.client.force_login(User.objects.create_superuser("ega", "", PASSWORD))

    def act(self, action):
        data = {"action": action, "_selected_action": [self.comment.pk]}
        self.assertEqual(self.client.post(reverse(LIST), data).status_code, 302)
        self.comment.refresh_from_db()

    def test_pages_open(self):
        for query in ("", "?q=ali", "?q=bulut", "?hidden__exact=0", f"?user__id__exact={self.ali.pk}"):
            self.assertContains(self.client.get(reverse(LIST) + query), "Reklama matni")
        page = self.client.get(reverse("admin:comments_comment_change", args=[self.comment.pk]))
        self.assertContains(page, f"/articles/bulut?comment={self.comment.pk}#comment-{self.comment.pk}")
        self.assertEqual(self.client.get(reverse("admin:comments_comment_add")).status_code, 403)
        self.assertContains(self.client.get(reverse("admin:auth_user_change", args=[self.ali.pk])), "1 ta izoh")
        self.assertContains(self.client.get(reverse("admin:portfolio_post_change", args=[self.post.pk])), "Izoh yozish ochiq")

    def test_hide_and_show(self):
        self.act("hide")
        self.assertEqual(self.read()["count"], 0)
        self.act("show")
        self.assertEqual(self.read()["count"], 1)

    def test_new_comments_are_counted_on_the_first_page(self):
        home = reverse("admin:index")
        self.assertContains(self.client.get(home), "1 ta yangi izoh")
        self.assertContains(self.client.get(reverse(LIST) + "?reviewed__exact=0"), "Reklama matni")
        self.act("review")
        self.assertNotContains(self.client.get(home), "yangi izoh")
        # Editing a reviewed comment makes it new again.
        self.call("patch", f"comments/{self.comment.pk}/", {"text": "Boshqa reklama"}, key=self.key)
        self.assertContains(self.client.get(home), "1 ta yangi izoh")
        self.act("hide")
        self.assertNotContains(self.client.get(home), "yangi izoh")

    def test_own_comments_are_not_news(self):
        key = self.call("post", "login/", {"login": "ega", "password": PASSWORD}).json()["key"]
        self.assertTrue(self.add("egasining gapi", key=key).reviewed)

    def test_panel_speaks_uzbek(self):
        self.assertContains(self.client.get(reverse("admin:jsi18n")), "Hammasini tanlash")
        page = self.client.get(reverse("admin:auth_user_changelist"))
        self.assertContains(page, "- Tanlang -")
        self.assertNotContains(page, "Select an option")
        self.assertContains(page, "Saytni ko", count=1)
        self.client.logout()
        page = self.client.get(reverse("admin:login"))
        self.assertContains(page, 'value="Kirish"')
        self.assertContains(page, "Login:")

    def test_words_are_not_edited(self):
        url = reverse("admin:comments_comment_change", args=[self.comment.pk])
        self.client.post(url, {"text": "boshqa gap", "hidden": "on"})
        self.comment.refresh_from_db()
        self.assertEqual((self.comment.text, self.comment.hidden), ("Reklama matni", True))

    def test_deleted_leftovers_are_not_listed(self):
        self.add("javob", key=self.other, parent=self.comment.pk)
        self.comment.remove()
        response = self.client.get(reverse(LIST))
        self.assertContains(response, "javob")
        self.assertNotContains(response, "O'chirilgan izoh")

    def test_admin_delete_keeps_other_peoples_replies(self):
        self.add("javob", key=self.other, parent=self.comment.pk)
        url = reverse("admin:comments_comment_delete", args=[self.comment.pk])
        self.assertEqual(self.client.post(url, {"post": "yes"}).status_code, 302)
        self.assertEqual(sorted(Comment.objects.values_list("text", flat=True)), ["", "javob"])
        data = {"action": "delete_selected", "_selected_action": [Comment.objects.get(text="javob").pk], "post": "yes"}
        self.assertEqual(self.client.post(reverse(LIST), data).status_code, 302)
        self.assertEqual(self.read()["threads"], [])

    def test_the_database_itself_cleans_up(self):
        """Code from an older version doesn't know that comments exist."""
        self.add("javob", key=self.other, parent=self.comment.pk)
        with connection.cursor() as cursor:
            cursor.execute("DELETE FROM portfolio_post WHERE id = %s", [self.post.pk])
        self.assertFalse(Comment.objects.exists())

    def test_admin_deletes_an_account_with_comments(self):
        self.add("javob", key=self.other, parent=self.comment.pk)
        response = self.client.post(reverse("admin:auth_user_delete", args=[self.ali.pk]), {"post": "yes"})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(sorted(Comment.objects.values_list("text", flat=True)), ["", "javob"])
