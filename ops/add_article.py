# Run by ops/add-article.sh inside Django. Reads one folder of content/articles as a tar from stdin.
import json
import sys
import tarfile

from django.db import transaction

from portfolio.models import Post, Topic
from quizzes.models import Question, Quiz

files = {}
with tarfile.open(fileobj=sys.stdin.buffer, mode="r|") as tar:
    for member in tar:
        if member.isfile():
            slug, name = member.name.split("/")
            files[name] = tar.extractfile(member).read().decode()

article = json.loads(files["article.json"])
quiz_fields = article.pop("quiz", None)


def save(entry):
    entry.full_clean()
    entry.save()
    return entry


# All or nothing: an existing address stops everything.
with transaction.atomic():
    topics = [Topic.objects.get(slug=topic) for topic in article.pop("topics")]
    texts = {"body_uz": files["uz.md"].strip(), "body_en": files["en.md"].strip()}
    added = [save(Post(kind="article", published=True, slug=slug, **texts, **article))]
    if quiz_fields:
        questions = quiz_fields.pop("questions")
        quiz = save(Quiz(published=True, slug=slug, **quiz_fields))
        for number, fields in enumerate(questions, 1):
            for name in ("options_uz", "options_en"):
                fields[name] = "\n".join(fields[name])
            save(Question(quiz=quiz, position=number, **fields))
        added.append(quiz)
    for entry in added:
        entry.topics.set(topics)

print("Added", " and ".join(entry.path for entry in added))
if quiz_fields:
    print("Right answers", [question.correct for question in quiz.questions.all()])
