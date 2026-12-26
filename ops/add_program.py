# Run by ops/add-program.sh inside Django. Reads one folder of content/open-source as a tar from stdin.
import json
import sys
import tarfile

from django.core.exceptions import ValidationError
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

# Readers send these folders too, so what is wrong is said in plain words.
if missing := {"program.json", "uz.md"} - files.keys():
    sys.exit(f"{slug}: these files are missing: {', '.join(sorted(missing))}")
try:
    program_fields = json.loads(files["program.json"])
except ValueError as error:
    sys.exit(f"{slug}/program.json isn't valid JSON: {error}")

quiz_fields = program_fields.pop("quiz", None)
author = program_fields.pop("author", None) or {}
texts = {
    field: files[name].decode().strip()
    for field, name in {
        "body_uz": "uz.md",
        "body_en": "en.md",
        "install_uz": "uz-install.md",
        "install_en": "en-install.md",
    }.items()
    if name in files
}


def save(entry, what):
    try:
        entry.full_clean()
    except ValidationError as error:
        problems = "\n".join(f"  {field}: {' '.join(messages)}" for field, messages in error.message_dict.items())
        sys.exit(f"{slug}, {what}:\n{problems}")
    entry.save()
    return entry


# All or nothing: an existing address stops everything.
try:
    with transaction.atomic():
        wanted = program_fields.pop("topics", [])
        topics = list(Topic.objects.filter(slug__in=wanted))
        if unknown := set(wanted) - {topic.slug for topic in topics}:
            known = ", ".join(Topic.objects.values_list("slug", flat=True))
            sys.exit(f"{slug}: there is no topic {', '.join(sorted(unknown))}. Use these: {known}")
        quiz = None
        if quiz_fields:
            questions = quiz_fields.pop("questions")
            quiz = save(Quiz(published=True, slug=slug, **quiz_fields), "quiz")
            for number, fields in enumerate(questions, 1):
                for name in ("options_uz", "options_en"):
                    fields[name] = "\n".join(fields.get(name, []))
                save(Question(quiz=quiz, position=number, **fields), f"question {number}")
            quiz.topics.set(topics)
        program = Program(
            published=True,
            slug=slug,
            quiz=quiz,
            author_name=author.get("name", ""),
            author_github=author.get("github", ""),
            **texts,
            **program_fields,
        )
        for name in ("cover.png", "cover.jpg"):
            if name in files:
                program.cover = ContentFile(files[name], name)
        save(program, "program.json")
        program.topics.set(topics)
except TypeError as error:
    # A name in program.json that the site doesn't know.
    sys.exit(f"{slug}: {error}")

print("Added", program.path)
if quiz:
    print("Added", quiz.path, "with right answers", [question.correct for question in quiz.questions.all()])
