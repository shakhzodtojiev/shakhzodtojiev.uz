import { postPath } from "@/components/PostList";
import { getPosts, getSite } from "@/lib/api";
import { SITE_URL } from "@/lib/copy";

export const dynamic = "force-dynamic";

const escape = (text: string) => text.replace(/[&<>"]/g, (c) => `&#${c.charCodeAt(0)};`);

/** Yangi maqola va yangiliklar o'zbek tilida. */
export async function GET() {
  const [{ profile }, articles, news] = await Promise.all([getSite("uz"), getPosts("article", "uz"), getPosts("news", "uz")]);
  const items = [...articles.items, ...news.items]
    .sort((a, b) => b.published_at.localeCompare(a.published_at))
    .map((post) => {
      const link = SITE_URL + postPath(post, "uz");
      return `<item><title>${escape(post.title)}</title><link>${link}</link><guid>${link}</guid><pubDate>${new Date(post.published_at).toUTCString()}</pubDate><description>${escape(post.summary)}</description></item>`;
    })
    .join("");
  const xml = `<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>${escape(profile.name)}</title><link>${SITE_URL}</link><description>${escape(profile.intro)}</description><language>uz</language>${items}</channel></rss>`;
  return new Response(xml, { headers: { "Content-Type": "application/rss+xml; charset=utf-8" } });
}
