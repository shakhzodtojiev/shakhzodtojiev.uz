# Run by ops/add-lesson.sh inside Django. Reads one folder of content/lessons as a tar from stdin.
import json
import sys
import tarfile

from django.db import transaction

from courses.models import Course, Lesson
from portfolio.models import Post, Topic
from quizzes.models import Question, Quiz

files = {}
with tarfile.open(fileobj=sys.stdin.buffer, mode="r|") as tar:
    for member in tar:
        if member.isfile():
            slug, name = member.name.split("/")
            files[name] = tar.extractfile(member).read().decode()

lesson = json.loads(files["lesson.json"])
quiz_fields = lesson.pop("quiz")
questions = quiz_fields.pop("questions")
final_quiz = lesson.pop("final_quiz", None)


def save(entry):
    entry.full_clean()
    entry.save()
    return entry


# All or nothing: an existing address or place in the course stops everything.
with transaction.atomic():
    course = Course.objects.get(slug=lesson.pop("course"))
    position = lesson.pop("position")
    if course.lessons.filter(position=position).exists():
        sys.exit(f"The course already has lesson {position}. Nothing was added.")
    topics = [Topic.objects.get(slug=topic) for topic in lesson.pop("topics")]
    texts = {"body_uz": files["uz.md"].strip(), "body_en": files["en.md"].strip()}
    post = save(Post(kind="article", published=True, slug=slug, **texts, **lesson))
    quiz = save(Quiz(published=True, slug=slug, **quiz_fields))
    for number, fields in enumerate(questions, 1):
        for name in ("options_uz", "options_en"):
            fields[name] = "\n".join(fields[name])
        save(Question(quiz=quiz, position=number, **fields))
    save(Lesson(course=course, post=post, quiz=quiz, position=position))
    for entry in (post, quiz):
        entry.topics.set(topics)
    if final_quiz:
        course.quiz = Quiz.objects.get(slug=final_quiz)
        save(course)

print("Added", post.path, "and", quiz.path, "with right answers", [q.correct for q in quiz.questions.all()])
