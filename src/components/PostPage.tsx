import type { Metadata } from "next";
import Link from "next/link";
import { notFound, permanentRedirect } from "next/navigation";
import { connection } from "next/server";
import { getPost, getPosts, getSite } from "@/lib/api";
import { copy, otherLang, PATHS, SITE_URL, type Kind, type Lang } from "@/lib/copy";
import { Comments } from "./comments/Comments";
import { Footer } from "./Footer";
import { Header } from "./Header";
import { JsonLd } from "./JsonLd";
import { Labs } from "./Labs";
import { LessonNav, LessonPlaceLine } from "./LessonNav";
import { Markdown } from "./Markdown";
import { PostList, PostMeta, postPath } from "./PostList";

const SCHEMA: Record<Kind, string> = { article: "BlogPosting", news: "NewsArticle", discussion: "DiscussionForumPosting" };

type Props = { params: Promise<{ slug: string }>; searchParams: Promise<{ preview?: string; comments?: string; comment?: string }> };

/** A single article, news item or community topic: six routes render it. */
export function postRoute(kind: Kind, lang: Lang) {
  const t = copy[lang];

  async function find({ params, searchParams }: Props) {
    await connection();
    const post = await getPost((await params).slug, lang, (await searchParams).preview);
    return post ?? notFound();
  }

  async function generateMetadata(props: Props): Promise<Metadata> {
    const [post, { profile }] = await Promise.all([find(props), getSite(lang)]);
    const description = post.summary || profile.intro;
    return {
      metadataBase: new URL(SITE_URL),
      title: `${post.title}, ${profile.name}`,
      description,
      robots: post.draft ? { index: false } : undefined,
      alternates: {
        // The canonical address of an untranslated article is the Uzbek one.
        canonical: postPath(post, post.lang),
        languages: post.lang === lang && lang === "uz" ? undefined : { uz: postPath(post, "uz"), en: postPath(post, "en") },
      },
      openGraph: {
        title: post.title,
        description,
        url: postPath(post, lang),
        type: "article",
        publishedTime: post.published_at,
        images: [post.cover?.url ?? profile.photo?.url ?? "/shakhzod.jpg"],
      },
    };
  }

  async function Page(props: Props) {
    const post = await find(props);
    if (post.kind !== kind) permanentRedirect(postPath(post, lang));
    const [{ profile }, { items }] = await Promise.all([getSite(lang), getPosts(kind, lang)]);
    const { comments, comment } = await props.searchParams;
    // A lesson leads to the next lesson instead of other articles.
    const more = post.lesson ? [] : items.filter(({ slug }) => slug !== post.slug).slice(0, 3);

    return (
      <>
        {!post.draft && (
          <JsonLd
            data={{
              "@type": SCHEMA[kind],
              headline: post.title,
              inLanguage: post.lang,
              datePublished: post.published_at,
              dateModified: post.updated_at,
              image: post.cover ? SITE_URL + post.cover.url : undefined,
              author: { "@type": "Person", name: profile.name, url: SITE_URL },
              mainEntityOfPage: SITE_URL + postPath(post, lang),
            }}
          />
        )}
        <Header lang={lang} section={kind} alternate={postPath(post, otherLang(lang))} />
        <main className="reading" id="main">
          {post.draft && <p className="notice-bar">{t.draft}</p>}
          <article lang={post.lang === lang ? undefined : post.lang}>
            <header>
              {post.lesson && <LessonPlaceLine lesson={post.lesson} lang={lang} />}
              <h1>{post.title}</h1>
              {post.summary && <p className="reading-lead">{post.summary}</p>}
              <PostMeta post={post} lang={lang} />
              {post.lang !== lang && t.onlyUzbek && (
                <p className="notice-bar" lang={lang}>
                  {t.onlyUzbek}
                </p>
              )}
            </header>
            {post.cover && <img className="cover" src={post.cover.url} width={post.cover.width} height={post.cover.height} alt="" />}
            <Markdown text={post.body} />
          </article>
          {post.labs.length > 0 && <Labs labs={post.labs} lang={lang} />}
          {post.lesson && <LessonNav lesson={post.lesson} lang={lang} after="article" />}
          {post.topics.length > 0 && (
            <nav className="topics" aria-label={t.topics}>
              {post.topics.map(({ slug, name }) => (
                <Link key={slug} href={`${PATHS[lang].home}?topic=${slug}`}>
                  {name}
                </Link>
              ))}
            </nav>
          )}
          {kind !== "news" && !post.draft && (
            <Comments lang={lang} slug={post.slug} path={postPath(post, lang)} place={{ page: comments, comment }} />
          )}
          {more.length > 0 && (
            <section className="more" aria-labelledby="more">
              <h2 id="more">{t.more[kind]}</h2>
              <PostList posts={more} lang={lang} />
            </section>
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
