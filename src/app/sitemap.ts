import type { MetadataRoute } from "next";
import { connection } from "next/server";
import { postPath } from "@/components/PostList";
import { getPosts, getSite } from "@/lib/api";
import { PATHS, SITE_URL, type Kind, type Section } from "@/lib/copy";
import { PRIVACY } from "@/lib/privacy";

async function allPosts(kind: Kind) {
  const first = await getPosts(kind, "en");
  const rest = await Promise.all(
    Array.from({ length: first.pages - 1 }, (_, i) => getPosts(kind, "en", undefined, String(i + 2))),
  );
  return [first, ...rest].flatMap(({ items }) => items);
}

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  await connection();
  const [{ projects }, articles, news, discussions] = await Promise.all([
    getSite("uz"),
    allPosts("article"),
    allPosts("news"),
    allPosts("discussion"),
  ]);

  // Empty sections aren't given to search engines.
  const sections: Section[] = ["home"];
  if (articles.length) sections.push("article");
  if (news.length) sections.push("news");
  if (discussions.length) sections.push("discussion");
  if (projects.length) sections.push("projects");

  const pair = (uz: string, en: string, lastModified?: string): MetadataRoute.Sitemap => {
    const languages = { uz: SITE_URL + uz.replace(/^\/$/, ""), en: SITE_URL + en };
    return Object.values(languages).map((url) => ({ url, lastModified, alternates: { languages } }));
  };

  return [
    ...sections.flatMap((section) => pair(PATHS.uz[section], PATHS.en[section])),
    ...pair(PRIVACY.uz, PRIVACY.en),
    ...[...articles, ...news, ...discussions].flatMap((post): MetadataRoute.Sitemap =>
      post.lang === "en"
        ? pair(postPath(post, "uz"), postPath(post, "en"), post.published_at)
        : [{ url: SITE_URL + postPath(post, "uz"), lastModified: post.published_at }],
    ),
  ];
}
