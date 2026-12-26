import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { connection } from "next/server";
import { getProgram, getSite } from "@/lib/api";
import { contributeCopy, WRITE } from "@/lib/contributeCopy";
import { copy, formatDate, otherLang, PATHS, SITE_URL, type Lang } from "@/lib/copy";
import { programCopy } from "@/lib/programCopy";
import { Footer } from "./Footer";
import { Header } from "./Header";
import { JsonLd } from "./JsonLd";
import { Markdown } from "./Markdown";
import { programPath } from "./ProgramList";
import { quizPath } from "./QuizList";

type Props = { params: Promise<{ slug: string }>; searchParams: Promise<{ preview?: string }> };

export function programRoute(lang: Lang) {
  const t = copy[lang];
  const c = programCopy[lang];

  async function find({ params, searchParams }: Props) {
    await connection();
    const program = await getProgram((await params).slug, lang, (await searchParams).preview);
    return program ?? notFound();
  }

  async function generateMetadata(props: Props): Promise<Metadata> {
    const [program, { profile }] = await Promise.all([find(props), getSite(lang)]);
    const description = program.summary || c.lead;
    return {
      metadataBase: new URL(SITE_URL),
      title: `${program.title}, ${profile.name}`,
      description,
      robots: program.draft ? { index: false } : undefined,
      alternates: {
        // The canonical address of an untranslated page is the Uzbek one.
        canonical: programPath(program, program.lang),
        languages:
          program.lang === lang && lang === "uz" ? undefined : { uz: programPath(program, "uz"), en: programPath(program, "en") },
      },
      openGraph: {
        title: program.title,
        description,
        url: programPath(program, lang),
        type: "article",
        publishedTime: program.published_at,
        images: [program.cover?.url ?? profile.photo?.url ?? "/shakhzod.jpg"],
      },
    };
  }

  async function Page(props: Props) {
    const [program, { profile }] = await Promise.all([find(props), getSite(lang)]);
    const { quiz, install, cover, author } = program;
    const mark = program.lang === lang ? undefined : program.lang;
    const facts = [
      { label: c.replaces, value: program.replaces },
      { label: c.license, value: program.license },
      { label: c.site, url: program.site_url },
      { label: c.code, url: program.repo_url },
    ].filter(({ value, url }) => value || url);

    return (
      <>
        {!program.draft && (
          <JsonLd
            data={{
              "@type": "TechArticle",
              headline: program.title,
              description: program.summary,
              inLanguage: program.lang,
              datePublished: program.published_at,
              dateModified: program.updated_at,
              image: cover ? SITE_URL + cover.url : undefined,
              author: author
                ? { "@type": "Person", name: author.name, url: author.github ? `https://github.com/${author.github}` : undefined }
                : { "@type": "Person", name: profile.name, url: SITE_URL },
              about: { "@type": "SoftwareApplication", name: program.title, url: program.site_url || undefined },
              mainEntityOfPage: SITE_URL + programPath(program, lang),
            }}
          />
        )}
        <Header lang={lang} section="program" alternate={programPath(program, otherLang(lang))} />
        <main className="reading" id="main">
          {program.draft && <p className="notice-bar">{t.draft}</p>}
          <article lang={mark}>
            <header>
              <h1>{program.title}</h1>
              {program.summary && <p className="reading-lead">{program.summary}</p>}
              {author && (
                <p className="meta" lang={lang}>
                  <span>
                    {contributeCopy[lang].writtenBy}:{" "}
                    {author.github ? (
                      <a href={`https://github.com/${author.github}`} rel="nofollow ugc noopener">
                        {author.name}
                      </a>
                    ) : (
                      author.name
                    )}
                  </span>
                </p>
              )}
              {program.lang !== lang && t.onlyUzbek && (
                <p className="notice-bar" lang={lang}>
                  {t.onlyUzbek}
                </p>
              )}
            </header>
            {facts.length > 0 && (
              <dl className="facts" lang={lang}>
                {facts.map(({ label, value, url }) => (
                  <div key={label}>
                    <dt>{label}</dt>
                    <dd>{url ? <a href={url}>{new URL(url).host.replace(/^www\./, "")}</a> : value}</dd>
                  </div>
                ))}
              </dl>
            )}
            {cover && <img className="cover" src={cover.url} width={cover.width} height={cover.height} alt="" />}
            <Markdown text={program.body} />
            {install && (
              <section className="program-part" id="install" aria-labelledby="install-title">
                <h2 id="install-title" lang={lang}>
                  {c.install}
                </h2>
                {program.tested_version && program.tested_at && (
                  <p className="program-note" lang={lang}>
                    {c.tested(program.tested_version, formatDate(program.tested_at, lang))}
                  </p>
                )}
                <Markdown text={install} />
              </section>
            )}
          </article>
          {program.video_url && (
            <section className="program-part" aria-labelledby="video-title">
              <h2 id="video-title">{c.video}</h2>
              <a className="cta" href={program.video_url}>
                {c.watch}
              </a>
            </section>
          )}
          {quiz && (
            <section className="program-part" aria-labelledby="quiz-title">
              <h2 id="quiz-title">{c.quiz}</h2>
              <p className="program-note">{c.quizText}</p>
              <Link className="cta" href={quizPath(quiz, lang)}>
                {c.solve}
              </Link>
            </section>
          )}
          {program.topics.length > 0 && (
            <nav className="topics" aria-label={t.topics}>
              {program.topics.map(({ slug, name }) => (
                <Link key={slug} href={`${PATHS[lang].home}?topic=${slug}`}>
                  {name}
                </Link>
              ))}
            </nav>
          )}
          <p className="quiz-all">
            <Link href={PATHS[lang].program}>{c.other}</Link>
            <Link href={PATHS[lang].contribute + WRITE}>{contributeCopy[lang].invite}</Link>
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
