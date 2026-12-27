import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { connection } from "next/server";
import { getCourse, getSite } from "@/lib/api";
import { copy, otherLang, PATHS, SITE_URL, type Lang } from "@/lib/copy";
import { courseCopy } from "@/lib/courseCopy";
import { coursePath } from "./CourseList";
import { Footer } from "./Footer";
import { Header } from "./Header";
import { quizPath } from "./QuizList";

type Props = { params: Promise<{ slug: string }>; searchParams: Promise<{ preview?: string }> };

export function courseRoute(lang: Lang) {
  const t = copy[lang];
  const c = courseCopy[lang];

  async function find({ params, searchParams }: Props) {
    await connection();
    const course = await getCourse((await params).slug, lang, (await searchParams).preview);
    return course ?? notFound();
  }

  async function generateMetadata(props: Props): Promise<Metadata> {
    const [course, { profile }] = await Promise.all([find(props), getSite(lang)]);
    const description = course.summary || c.lead;
    return {
      metadataBase: new URL(SITE_URL),
      title: `${course.title}, ${profile.name}`,
      description,
      robots: course.draft ? { index: false } : undefined,
      alternates: {
        // The canonical address of an untranslated course is the Uzbek one.
        canonical: coursePath(course, course.lang),
        languages:
          course.lang === lang && lang === "uz" ? undefined : { uz: coursePath(course, "uz"), en: coursePath(course, "en") },
      },
      openGraph: {
        title: course.title,
        description,
        url: coursePath(course, lang),
        type: "website",
        images: [profile.photo?.url ?? "/shakhzod.jpg"],
      },
    };
  }

  async function Page(props: Props) {
    const course = await find(props);
    const mark = (item: { lang: Lang }) => (item.lang === lang ? undefined : item.lang);

    return (
      <>
        <Header lang={lang} section="course" alternate={coursePath(course, otherLang(lang))} />
        <main className="reading" id="main">
          {course.draft && <p className="notice-bar">{t.draft}</p>}
          <header lang={mark(course)}>
            <h1>{course.title}</h1>
            {course.summary && <p className="reading-lead">{course.summary}</p>}
            <p className="meta" lang={lang}>
              {c.count(course.lessons.length)}
            </p>
            {course.lang !== lang && t.onlyUzbek && (
              <p className="notice-bar" lang={lang}>
                {t.onlyUzbek}
              </p>
            )}
          </header>
          <h2 className="hidden">{c.lessons}</h2>
          <ol className="lessons">
            {course.lessons.map((lesson) => (
              <li key={lesson.slug} lang={mark(lesson)}>
                <h3>
                  {/* A draft lesson has no public address yet. */}
                  {lesson.draft ? lesson.title : <Link href={`${PATHS[lang].article}/${lesson.slug}`}>{lesson.title}</Link>}
                </h3>
                {lesson.summary && <p>{lesson.summary}</p>}
                <p className="meta" lang={lang}>
                  <span>{t.minutes(lesson.minutes)}</span>
                  {lesson.labs > 0 && <span>{c.labs(lesson.labs)}</span>}
                  {lesson.draft && <span>{c.draft}</span>}
                  {lesson.quiz && <Link href={quizPath(lesson.quiz, lang)}>{c.quiz}</Link>}
                </p>
              </li>
            ))}
          </ol>
          {course.quiz && (
            <section className="lesson-final" aria-labelledby="final">
              <h2 id="final">{c.final}</h2>
              <p>{c.finalText}</p>
              <Link className="cta" href={quizPath(course.quiz, lang)}>
                {c.solveFinal}
              </Link>
            </section>
          )}
          <p className="quiz-all">
            <Link href={PATHS[lang].course}>{c.other}</Link>
          </p>
        </main>
        <div className="band">
          <Footer lang={lang} />
        </div>
      </>
    );
  }

  return { generateMetadata, Page };
}
