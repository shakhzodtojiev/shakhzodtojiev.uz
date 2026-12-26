import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { connection } from "next/server";
import { getMe } from "@/lib/account";
import { getQuiz, getSite } from "@/lib/api";
import { copy, otherLang, PATHS, SITE_URL, type Lang } from "@/lib/copy";
import { programCopy } from "@/lib/programCopy";
import { quizCopy } from "@/lib/quizCopy";
import { Footer } from "./Footer";
import { Header } from "./Header";
import { LessonNav, LessonPlaceLine } from "./LessonNav";
import { Markdown } from "./Markdown";
import { QuizForm } from "./QuizForm";
import { programPath } from "./ProgramList";
import { quizPath } from "./QuizList";

type Props = { params: Promise<{ slug: string }>; searchParams: Promise<{ preview?: string }> };

export function quizRoute(lang: Lang) {
  const t = copy[lang];

  async function find({ params, searchParams }: Props) {
    await connection();
    const quiz = await getQuiz((await params).slug, lang, (await searchParams).preview);
    return quiz ?? notFound();
  }

  async function generateMetadata(props: Props): Promise<Metadata> {
    const [quiz, { profile }] = await Promise.all([find(props), getSite(lang)]);
    const description = quiz.summary || quizCopy[lang].lead;
    return {
      metadataBase: new URL(SITE_URL),
      title: `${quiz.title}, ${profile.name}`,
      description,
      robots: quiz.draft ? { index: false } : undefined,
      alternates: {
        // The canonical address of an untranslated quiz is the Uzbek one.
        canonical: quizPath(quiz, quiz.lang),
        languages: quiz.lang === lang && lang === "uz" ? undefined : { uz: quizPath(quiz, "uz"), en: quizPath(quiz, "en") },
      },
      openGraph: {
        title: quiz.title,
        description,
        url: quizPath(quiz, lang),
        type: "website",
        images: [profile.photo?.url ?? "/shakhzod.jpg"],
      },
    };
  }

  async function Page(props: Props) {
    const quiz = await find(props);
    const { preview } = await props.searchParams;
    // A draft is only tried out, so its result isn't kept.
    const member = !quiz.draft && Boolean(await getMe().catch(() => null));
    const path = quizPath(quiz, lang);

    return (
      <>
        <Header lang={lang} section="quiz" alternate={quizPath(quiz, otherLang(lang))} />
        <main className="reading" id="main">
          {quiz.draft && <p className="notice-bar">{t.draft}</p>}
          <header lang={quiz.lang === lang ? undefined : quiz.lang}>
            {quiz.lesson && <LessonPlaceLine lesson={quiz.lesson} lang={lang} />}
            <h1>{quiz.title}</h1>
            {quiz.summary && <p className="reading-lead">{quiz.summary}</p>}
            <p className="meta" lang={lang}>
              {quizCopy[lang].count(quiz.questions.length)}
            </p>
            {quiz.lang !== lang && t.onlyUzbek && (
              <p className="notice-bar" lang={lang}>
                {t.onlyUzbek}
              </p>
            )}
          </header>
          {/* Markdown is turned into HTML here, so the browser doesn't download the library for it. */}
          <QuizForm
            lang={lang}
            textLang={quiz.lang}
            slug={quiz.slug}
            member={member}
            preview={quiz.draft ? preview : undefined}
            path={quiz.draft && preview ? `${path}?${new URLSearchParams({ preview })}` : path}
            questions={quiz.questions.map(({ id, text, options }) => ({ id: String(id), options, text: <Markdown text={text} /> }))}
          />
          {quiz.lesson ? (
            <LessonNav lesson={quiz.lesson} lang={lang} after="quiz" />
          ) : (
            <p className="quiz-all">
              {quiz.program && <Link href={programPath(quiz.program, lang)}>{programCopy[lang].back(quiz.program.title)}</Link>}
              <Link href={PATHS[lang].quiz}>{quizCopy[lang].all}</Link>
            </p>
          )}
        </main>
        <div className="band">
          <Footer lang={lang} />
        </div>
      </>
    );
  }

  return { generateMetadata, Page };
}
