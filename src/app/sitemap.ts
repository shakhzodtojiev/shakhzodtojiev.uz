import type { MetadataRoute } from "next";
import { connection } from "next/server";
import { coursePath } from "@/components/CourseList";
import { postPath } from "@/components/PostList";
import { programPath } from "@/components/ProgramList";
import { quizPath } from "@/components/QuizList";
import { getCourses, getPosts, getPrograms, getQuizzes, getSite } from "@/lib/api";
import { PATHS, SITE_URL, type Kind, type Lang, type Section } from "@/lib/copy";
import { PRIVACY } from "@/lib/privacy";

async function every<T>(get: (page?: string) => Promise<{ items: T[]; pages: number }>) {
  const first = await get();
  const rest = await Promise.all(Array.from({ length: first.pages - 1 }, (_, i) => get(String(i + 2))));
  return [first, ...rest].flatMap(({ items }) => items);
}

const allPosts = (kind: Kind) => every((page) => getPosts(kind, "en", undefined, page));

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  await connection();
  const [{ projects, tasks }, articles, news, discussions, { items: courses }, quizzes, programs] = await Promise.all([
    getSite("uz"),
    allPosts("article"),
    allPosts("news"),
    allPosts("discussion"),
    getCourses("en"),
    every((page) => getQuizzes("en", undefined, page)),
    every((page) => getPrograms("en", undefined, page)),
  ]);

  // Empty sections aren't given to search engines.
  const sections: Section[] = ["home"];
  if (articles.length) sections.push("article");
  if (news.length) sections.push("news");
  if (discussions.length) sections.push("discussion");
  if (courses.length) sections.push("course");
  if (quizzes.length) sections.push("quiz");
  if (programs.length) sections.push("program");
  if (tasks.length) sections.push("contribute");
  if (projects.length) sections.push("projects");

  const pair = (uz: string, en: string, lastModified?: string): MetadataRoute.Sitemap => {
    const languages = { uz: SITE_URL + uz.replace(/^\/$/, ""), en: SITE_URL + en };
    return Object.values(languages).map((url) => ({ url, lastModified, alternates: { languages } }));
  };

  // Without a translation only the Uzbek address is given.
  const entry = (item: { lang: string; published_at: string }, path: (lang: Lang) => string): MetadataRoute.Sitemap =>
    item.lang === "en"
      ? pair(path("uz"), path("en"), item.published_at)
      : [{ url: SITE_URL + path("uz"), lastModified: item.published_at }];

  return [
    ...sections.flatMap((section) => pair(PATHS.uz[section], PATHS.en[section])),
    ...pair(PRIVACY.uz, PRIVACY.en),
    ...[...articles, ...news, ...discussions].flatMap((post) => entry(post, (lang) => postPath(post, lang))),
    ...courses.flatMap((course) => entry(course, (lang) => coursePath(course, lang))),
    ...quizzes.flatMap((quiz) => entry(quiz, (lang) => quizPath(quiz, lang))),
    ...programs.flatMap((program) => entry(program, (lang) => programPath(program, lang))),
  ];
}
