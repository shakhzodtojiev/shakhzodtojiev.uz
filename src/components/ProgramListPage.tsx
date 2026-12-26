import Link from "next/link";
import { connection } from "next/server";
import { getPrograms } from "@/lib/api";
import { contributeCopy, WRITE } from "@/lib/contributeCopy";
import { copy, PATHS, type Lang } from "@/lib/copy";
import { programCopy } from "@/lib/programCopy";
import { Footer } from "./Footer";
import { Header } from "./Header";
import { Pages } from "./Pages";
import { ProgramList } from "./ProgramList";
import { TopicFilter } from "./TopicFilter";

type Query = Promise<{ topic?: string; page?: string }>;

export async function ProgramListPage({ lang, searchParams }: { lang: Lang; searchParams: Query }) {
  await connection();
  const { topic, page: asked } = await searchParams;
  const { items, topics, page, pages } = await getPrograms(lang, topic, asked);
  const t = copy[lang];
  const path = PATHS[lang].program;

  return (
    <>
      <Header lang={lang} section="program" />
      <main className="listing" id="main">
        <h1>{t.sections.program}</h1>
        <p className="listing-lead">{programCopy[lang].lead}</p>
        <TopicFilter lang={lang} path={path} topics={topics} current={topic} />
        {items.length > 0 ? <ProgramList programs={items} lang={lang} /> : <p className="empty">{t.empty.program}</p>}
        <p className="listing-beside">
          <Link href={PATHS[lang].contribute + WRITE}>{contributeCopy[lang].invite}</Link>
        </p>
        <Pages lang={lang} path={path} topic={topic} page={page} pages={pages} />
      </main>
      <div className="band">
        <Footer lang={lang} />
      </div>
    </>
  );
}
