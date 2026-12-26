import Link from "next/link";
import { connection } from "next/server";
import { getQuizzes } from "@/lib/api";
import { copy, PATHS, type Lang } from "@/lib/copy";
import { quizCopy } from "@/lib/quizCopy";
import { Footer } from "./Footer";
import { Header } from "./Header";
import { Pages } from "./Pages";
import { QuizList } from "./QuizList";
import { TopicFilter } from "./TopicFilter";

type Query = Promise<{ topic?: string; page?: string }>;

export async function QuizListPage({ lang, searchParams }: { lang: Lang; searchParams: Query }) {
  await connection();
  const { topic, page: asked } = await searchParams;
  const { items, topics, page, pages } = await getQuizzes(lang, topic, asked);
  const t = copy[lang];
  const path = PATHS[lang].quiz;

  return (
    <>
      <Header lang={lang} section="quiz" />
      <main className="listing" id="main">
        <h1>{t.sections.quiz}</h1>
        <p className="listing-lead">{quizCopy[lang].lead}</p>
        <p className="listing-beside">
          <Link href={PATHS[lang].ranking}>{quizCopy[lang].seeRanking}</Link>
        </p>
        <TopicFilter lang={lang} path={path} topics={topics} current={topic} />
        {items.length > 0 ? <QuizList quizzes={items} lang={lang} /> : <p className="empty">{t.empty.quiz}</p>}
        <Pages lang={lang} path={path} topic={topic} page={page} pages={pages} />
      </main>
      <div className="band">
        <Footer lang={lang} />
      </div>
    </>
  );
}
