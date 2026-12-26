import logging
import re

from django.core.management.base import BaseCommand
from django.db.models import F
from django.utils import timezone

from contribute import github
from contribute.models import ISSUE, Task

log = logging.getLogger(__name__)

# GitHub allows 60 requests an hour from one address, and other programs on the server may need some.
CHECKS = 40
LABELS = ("good first issue", "help wanted")
# One busy project doesn't fill the whole list.
FROM_ONE_PROJECT = 3


class Command(BaseCommand):
    help = "Takes finished tasks off the site and looks for new ones on GitHub."

    def handle(self, *args, **options):
        try:
            checked, closed = self.check()
            found = self.find()
        except github.Limited:
            self.stdout.write("GitHub's hourly limit is used up, the rest is checked next time.")
            return
        self.stdout.write(f"Checked {checked}, no longer open {closed}, newly found {found}.")

    def check(self):
        """The ones checked longest ago go first."""
        tasks = list(Task.objects.on_github().order_by(F("checked_at").asc(nulls_first=True), "pk")[:CHECKS])
        closed = 0
        for task in tasks:
            try:
                issue = github.issue(*task.issue)
            except OSError as error:
                log.warning("GitHub, %s: %s", task.url, error)
                continue
            # A task someone has already taken isn't offered either.
            is_open = bool(issue) and issue["state"] == "open" and not issue["assignees"]
            if task.state == Task.State.FOUND and not is_open:
                task.delete()
            else:
                Task.objects.filter(pk=task.pk).update(open=is_open, checked_at=timezone.now())
            closed += task.open and not is_open
        return len(tasks), closed

    def find(self):
        """New ones wait in the admin panel: they are other people's words, so they never go out unread."""
        found = 0
        for label in LABELS:
            try:
                issues = github.search(label)
            except OSError as error:
                log.warning("GitHub, search: %s", error)
                continue
            for issue in issues:
                url = issue["html_url"]
                match = ISSUE.fullmatch(url)
                if not match or len(url) > 200:
                    continue
                repository = match[1]
                waiting = Task.objects.filter(url__startswith=f"https://github.com/{repository}/issues/")
                if waiting.filter(url=url).exists() or waiting.exclude(state=Task.State.SKIPPED).count() >= FROM_ONE_PROJECT:
                    continue
                Task.objects.create(
                    state=Task.State.FOUND,
                    project=repository.split("/")[1][:80],
                    url=url,
                    found_title=re.sub(r"\s+", " ", issue["title"]).strip()[:300],
                    checked_at=timezone.now(),
                )
                found += 1
        return found
