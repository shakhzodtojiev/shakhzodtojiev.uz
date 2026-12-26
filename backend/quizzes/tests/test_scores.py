from django.contrib.auth.models import User
from django.utils import timezone

from accounts.models import Member
from accounts.tests.base import ApiTest
from quizzes.models import Score

from .test_quizzes import question, quiz


class ScoreTests(ApiTest):
    def take(self, item, key=None, right=True, query=""):
        """Answers every question: "4" is right, "3" isn't."""
        answers = {str(q.pk): 1 if right else 0 for q in item.questions.all()}
        return self.call("post", f"quizzes/{item.slug}/check/{query}", {"answers": answers}, key)

    def ranked(self, username, **changes):
        user, key = self.member(username, **changes)
        Member.objects.filter(user=user).update(ranked=True)
        return user, key

    def ranking(self):
        items = self.call("get", "ranking/").json()["items"]
        return [(item["place"], item["author"]["username"], item["points"]) for item in items]

    def test_visitors_leave_nothing_behind(self):
        response = self.take(quiz())
        self.assertEqual((response.status_code, response.json()["score"], response.json()["saved"]), (200, 1, None))
        self.assertFalse(Score.objects.exists())

    def test_the_first_and_the_best_results_are_kept(self):
        item = quiz(questions=2)
        user, key = self.member()
        self.assertEqual(self.take(item, key, right=False).json()["saved"], "first")
        self.assertEqual(self.take(item, key).json()["saved"], "again")
        self.take(item, key, right=False)
        score = Score.objects.get(user=user, quiz=item)
        self.assertEqual((score.first, score.best, score.total, score.tries), (0, 2, 2, 3))

    def test_an_unfinished_quiz_and_a_draft_are_not_counted(self):
        user, key = self.member()
        shown, draft = quiz(questions=2), quiz("Qoralama", published=False)
        first = shown.questions.first()
        response = self.call("post", f"quizzes/{shown.slug}/check/", {"answers": {str(first.pk): 1}}, key)
        self.assertEqual(response.status_code, 400)
        self.assertIsNone(self.take(draft, key, query=f"?preview={draft.preview_token()}").json()["saved"])
        self.assertFalse(Score.objects.exists())

    def test_a_dead_key_is_refused(self):
        self.assertEqual(self.take(quiz(), "eskirgan").status_code, 401)

    def test_changed_questions_replace_the_old_best(self):
        item = quiz(questions=1)
        user, key = self.member()
        self.take(item, key)
        question(item, "Yangi savol")
        self.take(item, key, right=False)
        score = Score.objects.get()
        self.assertEqual((score.first, score.best, score.total), (1, 0, 2))

    def test_the_ranking_counts_first_tries_and_shares_places(self):
        small, big = quiz("Kichik", questions=1), quiz("Katta", questions=2)
        people = {name: self.ranked(name)[1] for name in ("ali", "vali", "gani")}
        self.take(small, people["ali"])
        self.take(big, people["vali"], right=False)
        self.take(big, people["vali"])
        self.take(small, people["gani"])
        self.assertEqual(self.ranking(), [(1, "ali", 1), (1, "gani", 1), (3, "vali", 0)])
        self.take(big, people["gani"])
        self.assertEqual(self.ranking(), [(1, "gani", 3), (2, "ali", 1), (3, "vali", 0)])
        self.assertEqual(self.call("get", "ranking/").json()["most"], 3)

    def test_nobody_is_in_the_ranking_without_agreeing(self):
        item = quiz()
        user, key = self.member()
        self.take(item, key)
        self.assertEqual(self.ranking(), [])
        self.assertEqual(self.call("get", "members/ali/scores/").status_code, 404)
        self.assertIsNone(self.call("get", "me/scores/", key=key).json()["place"])
        self.assertTrue(self.call("patch", "me/", {"ranked": True}, key).json()["ranked"])
        self.assertEqual(self.ranking(), [(1, "ali", 1)])
        self.assertEqual(self.call("get", "me/scores/", key=key).json()["place"], 1)
        shown = self.call("get", "members/ali/scores/").json()
        self.assertEqual((shown["points"], shown["items"][0]["slug"], shown["items"][0]["best"]), (1, item.slug, 1))
        self.assertNotIn("first_at", shown["items"][0])

    def test_hidden_blocked_and_admin_accounts(self):
        item = quiz()
        for name in ("yashirin", "bloklangan", "xodim"):
            self.take(item, self.ranked(name)[1])
        Member.objects.filter(user__username="yashirin").update(public=False)
        User.objects.filter(username="bloklangan").update(is_active=False)
        User.objects.filter(username="xodim").update(is_staff=True)
        # A hidden profile can join with its name, its address stays secret.
        self.assertEqual(self.ranking(), [(1, None, 1)])
        self.assertEqual(self.call("get", "members/yashirin/scores/").status_code, 404)

    def test_hidden_quizzes_leave_the_ranking(self):
        item = quiz()
        self.take(item, self.ranked("ali")[1])
        item.published = False
        item.save()
        self.assertEqual(self.ranking(), [])

    def test_my_results_can_be_deleted(self):
        user, key = self.member()
        other, other_key = self.member("vali")
        item = quiz()
        self.take(item, key)
        self.take(item, other_key)
        self.assertEqual(self.call("delete", "me/scores/", key=key).status_code, 204)
        self.assertEqual(list(Score.objects.values_list("user", flat=True)), [other.pk])
        self.assertEqual(self.call("delete", "me/scores/").status_code, 401)

    def test_results_go_with_the_account_and_with_the_quiz(self):
        first, second = quiz("Birinchi"), quiz("Ikkinchi")
        user, key = self.member()
        self.take(first, key)
        self.take(second, key)
        first.delete()
        self.assertEqual(Score.objects.count(), 1)
        user.delete()
        self.assertEqual(Score.objects.count(), 0)

    def test_titles_follow_the_language(self):
        item = quiz("Docker", questions=0, title_en="Docker basics")
        question(item, options="3\n*4", text_en="2 + 2?", options_en="3\n4")
        user, key = self.member()
        self.take(item, key)
        found = self.call("get", "me/scores/?lang=en", key=key).json()["items"][0]
        self.assertEqual((found["title"], found["lang"]), ("Docker basics", "en"))
        self.assertLess(Score.objects.get().last_at, timezone.now())
