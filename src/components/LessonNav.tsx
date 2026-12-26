import Link from "next/link";
import type { EntryLink, LessonPlace } from "@/lib/api";
import { PATHS, type Lang } from "@/lib/copy";
import { courseCopy } from "@/lib/courseCopy";
import { coursePath } from "./CourseList";
import { quizPath } from "./QuizList";

type Props = { lesson: LessonPlace; lang: Lang };

/** Above the title: which course this is, and which lesson of it. */
export function LessonPlaceLine({ lesson, lang }: Props) {
  return (
    <p className="lesson-place" lang={lang}>
      <Link href={coursePath(lesson.course, lang)} lang={lesson.course.lang}>
        {lesson.course.title}
      </Link>
      <span>{courseCopy[lang].place(lesson.number, lesson.total)}</span>
    </p>
  );
}

/** Under a lesson, or under its quiz: what comes next. */
export function LessonNav({ lesson, lang, after }: Props & { after: "article" | "quiz" }) {
  const t = courseCopy[lang];
  const { quiz, final, previous, next, article } = lesson;
  const steps = [after === "article" ? { label: t.previous, entry: previous } : { label: t.back, entry: article }, { label: t.next, entry: next }]
    .filter((step): step is { label: string; entry: EntryLink } => step.entry !== null);

  return (
    <nav className="lesson-nav" aria-label={t.course}>
      {after === "article" && quiz && (
        <Link className="cta" href={quizPath(quiz, lang)}>
          {t.solve}
        </Link>
      )}
      {/* A last lesson with its own quiz offers the final one after that quiz. */}
      {final && (after === "quiz" || !quiz) && (
        <Link className="cta" href={quizPath(final, lang)}>
          {t.solveFinal}
        </Link>
      )}
      {steps.length > 0 && (
        <ul>
          {steps.map(({ label, entry }) => (
            <li key={label} className={entry === next ? "lesson-next" : undefined}>
              <Link href={`${PATHS[lang].article}/${entry.slug}`}>
                <span>{label}</span>
                <b lang={entry.lang === lang ? undefined : entry.lang}>{entry.title}</b>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </nav>
  );
}
