import Link from "next/link";
import { connection } from "next/server";
import { getTasks } from "@/lib/api";
import { contributeCopy, REPOSITORY, WRITE } from "@/lib/contributeCopy";
import { copy, PATHS, type Lang } from "@/lib/copy";
import { Footer } from "./Footer";
import { Header } from "./Header";
import { TaskList } from "./TaskList";

export async function ContributePage({ lang, searchParams }: { lang: Lang; searchParams: Promise<{ kind?: string }> }) {
  await connection();
  const asked = (await searchParams).kind;
  const { items, kinds, guide } = await getTasks(lang, asked);
  const kind = kinds.find((name) => name === asked);
  const t = copy[lang];
  const c = contributeCopy[lang];
  const path = PATHS[lang].contribute;

  return (
    <>
      <Header lang={lang} section="contribute" />
      <main className="listing" id="main">
        <h1>{t.sections.contribute}</h1>
        <p className="listing-lead">{c.lead}</p>
        {guide && (
          <p className="listing-beside">
            {c.guide} <Link href={`${PATHS[lang].article}/${guide}`}>{c.guideLink}</Link>
          </p>
        )}
        {kinds.length > 1 && (
          <nav className="topics" aria-label={c.filter}>
            {[undefined, ...kinds].map((name) => (
              <Link key={name ?? "all"} href={name ? `${path}?kind=${name}` : path} scroll={false} aria-current={name === kind ? "true" : undefined}>
                {name ? c.kinds[name] : t.allTopics}
              </Link>
            ))}
          </nav>
        )}
        {items.length > 0 ? <TaskList tasks={items} lang={lang} /> : <p className="empty">{c.empty}</p>}
        {items.length > 0 && <p className="listing-note">{c.how}</p>}
        <section className="program-part write-page" id={WRITE.slice(1)} aria-labelledby="write-title">
          <h2 id="write-title">{c.write}</h2>
          <p className="program-note">{c.writeText}</p>
          <ol className="steps">
            {c.writeSteps.map((step) => (
              <li key={step}>{step}</li>
            ))}
          </ol>
          <p className="write-links">
            <a className="cta" href={`${REPOSITORY}/blob/master/CONTRIBUTING.md`}>
              {c.writeLink}
            </a>
            <a href={`${REPOSITORY}/issues/new?template=program.yml`}>{c.suggest}</a>
          </p>
        </section>
      </main>
      <div className="band">
        <Footer lang={lang} />
      </div>
    </>
  );
}
