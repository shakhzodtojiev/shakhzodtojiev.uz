import Link from "next/link";
import { connection } from "next/server";
import { getMe } from "@/lib/account";
import { getPosts } from "@/lib/api";
import { copy, PATHS, type Kind, type Lang } from "@/lib/copy";
import { Footer } from "./Footer";
import { Header } from "./Header";
import { PostList } from "./PostList";
import { TopicFilter } from "./TopicFilter";

type Query = Promise<{ topic?: string; page?: string }>;

export async function PostListPage({ kind, lang, searchParams }: { kind: Kind; lang: Lang; searchParams: Query }) {
  await connection();
  const { topic, page: asked } = await searchParams;
  const { items, topics, page, pages } = await getPosts(kind, lang, topic, asked);
  const admin = kind === "discussion" && (await getMe().catch(() => null))?.admin;
  const t = copy[lang];
  const path = PATHS[lang][kind];
  const to = (n: number) => `${path}?${new URLSearchParams({ ...(topic && { topic }), page: String(n) })}`;

  return (
    <>
      <Header lang={lang} section={kind} />
      <main className="listing" id="main">
        <h1>{t.sections[kind]}</h1>
        {kind === "discussion" && <p className="listing-lead">{t.community}</p>}
        {admin && (
          <a className="cta" href={`${admin}portfolio/discussion/add/`}>
            {t.newTopic}
          </a>
        )}
        <TopicFilter lang={lang} path={path} topics={topics} current={topic} />
        {items.length > 0 ? <PostList posts={items} lang={lang} lead={kind !== "discussion"} /> : <p className="empty">{t.empty[kind]}</p>}
        {pages > 1 && (
          <nav className="pages" aria-label={t.page(page, pages)}>
            {page > 1 && <Link href={to(page - 1)}>{t.newer}</Link>}
            <span>{t.page(page, pages)}</span>
            {page < pages && <Link href={to(page + 1)}>{t.older}</Link>}
          </nav>
        )}
      </main>
      <div className="band">
        <Footer lang={lang} />
      </div>
    </>
  );
}
