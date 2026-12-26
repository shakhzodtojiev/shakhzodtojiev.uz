from io import StringIO
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import TestCase

from contribute import github
from contribute.models import Task
from portfolio.models import Post


def task(number=1, **fields):
    url = f"https://github.com/uzbek-net/dictionary/issues/{number}"
    return Task.objects.create(**{"project": "dictionary", "title_uz": f"{number}-ish", "url": url, **fields})


def found(number, repository="xinux-org/korrektor", title="Help wanted"):
    return {"html_url": f"https://github.com/{repository}/issues/{number}", "title": title}


OPEN = {"state": "open", "assignees": []}


class TaskTests(TestCase):
    def titles(self, query=""):
        return [item["title"] for item in self.client.get(f"/api/v1/tasks/{query}").json()["items"]]

    def sync(self, issue=OPEN, search=()):
        out = StringIO()
        with (
            patch("contribute.github.issue", side_effect=issue if callable(issue) else lambda *_: issue) as asked,
            patch("contribute.github.search", return_value=list(search)),
        ):
            call_command("sync_tasks", stdout=out)
        self.asked = asked.call_count
        return out.getvalue()

    def test_only_worded_open_tasks_show(self):
        task(1)
        task(2, state=Task.State.FOUND)
        task(3, state=Task.State.SKIPPED)
        task(4, open=False)
        task(5, title_uz="")
        self.assertEqual(self.titles(), ["1-ish"])
        self.assertEqual([item["title"] for item in self.client.get("/api/v1/site/").json()["tasks"]], ["1-ish"])
        self.assertEqual(self.client.get("/api/v1/site/?topic=cloud").json()["tasks"], [])

    def test_kinds_and_order(self):
        task(1, position=2)
        task(2, position=1, kind=Task.Kind.CODE)
        self.assertEqual(self.titles(), ["2-ish", "1-ish"])
        self.assertEqual(self.titles("?kind=code"), ["2-ish"])
        # A kind without tasks isn't a filter.
        self.assertEqual(self.titles("?kind=test"), ["2-ish", "1-ish"])
        self.assertEqual(self.client.get("/api/v1/tasks/").json()["kinds"], ["translation", "code"])

    def test_language(self):
        task(1, title_en="First", text_uz="Izoh", text_en="Note")
        task(2)
        items = self.client.get("/api/v1/tasks/?lang=en").json()["items"]
        self.assertEqual([(item["title"], item["lang"]) for item in items], [("2-ish", "uz"), ("First", "en")])

    def test_the_guide_shows_once_it_is_published(self):
        self.assertIsNone(self.client.get("/api/v1/tasks/").json()["guide"])
        slug = "first-open-source-contribution"
        Post.objects.create(title_uz="Birinchi hissa", slug=slug, body_uz="Matn", published=True)
        self.assertEqual(self.client.get("/api/v1/tasks/").json()["guide"], slug)

    def test_a_shown_task_needs_words(self):
        item = task(1, title_uz="", state=Task.State.FOUND)
        item.full_clean()
        item.state = Task.State.SHOWN
        with self.assertRaises(ValidationError):
            item.full_clean()

    def test_closed_taken_and_missing_tasks_leave_the_site(self):
        for gone in ({"state": "closed", "assignees": []}, {"state": "open", "assignees": [{"login": "ali"}]}, None):
            Task.objects.all().delete()
            item = task(1)
            self.assertIn("no longer open 1", self.sync(gone))
            self.assertEqual(self.titles(), [])
            # Reopened, it comes back.
            self.sync(OPEN)
            item.refresh_from_db()
            self.assertEqual((item.open, self.titles()), (True, ["1-ish"]))

    def test_tasks_outside_github_are_left_alone(self):
        task(1, url="https://hosted.weblate.org/projects/godot-engine/-/uz/")
        self.sync(None)
        self.assertEqual((self.asked, self.titles()), (0, ["1-ish"]))

    def test_new_ones_wait_for_the_owner(self):
        self.sync(search=[found(1, title="  Bir\n ikki "), found(1), {"html_url": "https://example.com/1", "title": "x"}])
        item = Task.objects.get()
        self.assertEqual((item.state, item.project, item.found_title), ("found", "korrektor", "Bir ikki"))
        self.assertEqual(self.titles(), [])

    def test_a_skipped_one_doesnt_come_back(self):
        self.sync(search=[found(1)])
        Task.objects.update(state=Task.State.SKIPPED)
        self.sync(search=[found(1)])
        self.assertEqual((Task.objects.count(), self.asked), (1, 0))

    def test_one_project_doesnt_fill_the_list(self):
        self.sync(search=[found(number) for number in range(1, 9)])
        self.assertEqual(Task.objects.count(), 3)

    def test_a_finished_find_disappears(self):
        self.sync(search=[found(1)])
        self.sync({"state": "closed", "assignees": []})
        self.assertFalse(Task.objects.exists())

    def test_github_trouble_changes_nothing(self):
        task(1)
        for trouble in (github.Limited(), TimeoutError()):

            def fail(*_, trouble=trouble):
                raise trouble

            with self.assertNoLogs("contribute", "ERROR"):
                self.sync(fail)
            self.assertEqual(self.titles(), ["1-ish"])
