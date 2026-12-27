# Run by ops/add-lesson.sh inside Django. Reads one folder of content/lessons as a tar from stdin.
import json
import sys
import tarfile

from django.db import transaction

from courses.models import Course, Lesson
from labs.models import Lab
from portfolio.models import Post, Topic
from quizzes.models import Question, Quiz

files = {}
with tarfile.open(fileobj=sys.stdin.buffer, mode="r|") as tar:
    for member in tar:
        if member.isfile():
            slug, name = member.name.split("/")
            files[name] = tar.extractfile(member).read().decode()

lesson = json.loads(files["lesson.json"])
topics = [Topic.objects.get(slug=topic) for topic in lesson.pop("topics")]


def save(entry):
    entry.full_clean()
    entry.save()
    return entry


def save_entry(entry):
    save(entry).topics.set(topics)
    return entry


def save_quiz(fields, **more):
    questions = fields.pop("questions")
    quiz = save_entry(Quiz(published=True, **fields, **more))
    for number, question in enumerate(questions, 1):
        for name in ("options_uz", "options_en"):
            question[name] = "\n".join(question[name])
        save(Question(quiz=quiz, position=number, **question))
    print("Added", quiz.path, "with right answers", [question.correct for question in quiz.questions.all()])
    return quiz


# All or nothing: an existing address or place in the course stops everything.
with transaction.atomic():
    course_slug, new_course = lesson.pop("course"), lesson.pop("new_course", None)
    course = Course.objects.filter(slug=course_slug).first()
    if course is None:
        if not new_course:
            sys.exit(f"There is no course {course_slug}. Nothing was added.")
        course = save_entry(Course(published=True, slug=course_slug, **new_course))
    position = lesson.pop("position")
    if course.lessons.filter(position=position).exists():
        sys.exit(f"The course already has lesson {position}. Nothing was added.")
    quiz = save_quiz(lesson.pop("quiz"), slug=slug)
    final_quiz, labs = lesson.pop("final_quiz", None), lesson.pop("labs", [])
    texts = {"body_uz": files["uz.md"].strip(), "body_en": files["en.md"].strip()}
    post = save_entry(Post(kind="article", published=True, slug=slug, **texts, **lesson))
    for number, lab in enumerate(labs, 1):
        name = lab.pop("file")
        code = {"code": files[f"{name}.rs"].strip(), "solution": files[f"{name}.solution.rs"].strip()}
        save(Lab(post=post, position=number, **code, **{**lab, "checks": "\n".join(lab.get("checks", []))}))
    save(Lesson(course=course, post=post, quiz=quiz, position=position))
    if final_quiz:
        # Either the address of a quiz that is already there, or a whole new one.
        course.quiz = Quiz.objects.get(slug=final_quiz) if isinstance(final_quiz, str) else save_quiz(final_quiz)
        save(course)

print("Added", post.path, "with", len(labs), "exercises")
