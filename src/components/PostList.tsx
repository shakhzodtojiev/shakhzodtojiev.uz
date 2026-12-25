import Link from "next/link";
import type { Post } from "@/lib/api";
import { copy, formatDate, PATHS, type Lang } from "@/lib/copy";

export const postPath = (post: Post, lang: Lang) => `${PATHS[lang][post.kind]}/${post.slug}`;

export function PostMeta({ post, lang }: { post: Post; lang: Lang }) {
  const t = copy[lang];
  return (
    <p className="meta">
      <time dateTime={post.published_at}>{formatDate(post.published_at, lang)}</time>
      {post.kind === "article" && <span>{t.minutes(post.minutes)}</span>}
      {post.comments !== undefined && <span>{t.comments(post.comments)}</span>}
      {Boolean(post.comments) && post.active_at && <span>{t.lastComment(formatDate(post.active_at, lang))}</span>}
    </p>
  );
}

/** `lead`: the first one is shown larger, with its picture. */
export function PostList({ posts, lang, lead = false }: { posts: Post[]; lang: Lang; lead?: boolean }) {
  return (
    <ol className={lead ? "posts posts-lead" : "posts"}>
      {posts.map((post, i) => (
        <li key={post.slug} lang={post.lang === lang ? undefined : post.lang}>
          {lead && i === 0 && post.cover && (
            <img src={post.cover.url} width={post.cover.width} height={post.cover.height} alt="" />
          )}
          <h3>
            <Link href={postPath(post, lang)}>{post.title}</Link>
          </h3>
          {post.summary && <p>{post.summary}</p>}
          <PostMeta post={post} lang={lang} />
        </li>
      ))}
    </ol>
  );
}
