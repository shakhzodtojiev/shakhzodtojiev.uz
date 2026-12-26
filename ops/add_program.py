# Run by ops/add-program.sh inside Django. Reads one folder of content/open-source as a tar from stdin.
import json
import sys
import tarfile

from django.core.files.base import ContentFile
from django.db import transaction

from opensource.models import Program
from portfolio.models import Topic
from quizzes.models import Question, Quiz

files = {}
with tarfile.open(fileobj=sys.stdin.buffer, mode="r|") as tar:
    for member in tar:
        if member.isfile():
            slug, name = member.name.split("/")
            files[name] = tar.extractfile(member).read()

program_fields = json.loads(files["program.json"])
quiz_fields = program_fields.pop("quiz")
questions = quiz_fields.pop("questions")
texts = {
    field: files[name].decode().strip()
    for field, name in {
        "body_uz": "uz.md",
        "body_en": "en.md",
        "install_uz": "uz-install.md",
        "install_en": "en-install.md",
    }.items()
}


def save(entry):
    entry.full_clean()
    entry.save()
    return entry


# All or nothing: an existing address stops everything.
with transaction.atomic():
    topics = [Topic.objects.get(slug=topic) for topic in program_fields.pop("topics")]
    quiz = save(Quiz(published=True, slug=slug, **quiz_fields))
    for number, fields in enumerate(questions, 1):
        for name in ("options_uz", "options_en"):
            fields[name] = "\n".join(fields[name])
        save(Question(quiz=quiz, position=number, **fields))
    program = Program(published=True, slug=slug, quiz=quiz, **texts, **program_fields)
    for name in ("cover.png", "cover.jpg"):
        if name in files:
            program.cover = ContentFile(files[name], name)
    save(program)
    for entry in (program, quiz):
        entry.topics.set(topics)

print("Added", program.path, "and", quiz.path, "with right answers", [q.correct for q in quiz.questions.all()])
