import type { Kind, Lang } from "./copy";

const API_URL = process.env.DJANGO_API_URL ?? "http://localhost:8000/api/v1";

export type Picture = { url: string; width: number; height: number };
export type Topic = { slug: string; name: string };

export type Project = {
  id: number;
  name: string;
  summary: string;
  description: string;
  stack: string[];
  status: "live" | "open" | "building";
  cover: Picture | null;
  repo_url: string;
  live_url: string;
};

export type Post = {
  slug: string;
  kind: Kind;
  title: string;
  summary: string;
  cover: Picture | null;
  topics: Topic[];
  minutes: number;
  lang: Lang;
  published_at: string;
  /** Only in lists of community topics */
  comments?: number;
  active_at?: string;
};

export type FullPost = Post & { body: string; updated_at: string; draft: boolean };
export type PostPage = { items: Post[]; topics: Topic[]; page: number; pages: number };

export type Site = {
  profile: { name: string; headline: string; title: string; intro: string; about: string; photo: Picture | null };
  links: { label: string; url: string }[];
  /** All topics */
  fields: Topic[];
  /** Topics with something published under them */
  topics: Topic[];
  articles: Post[];
  news: Post[];
  discussions: Post[];
  projects: Project[];
};

function url(path: string, params: Record<string, string | undefined>) {
  const query = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) if (value) query.set(key, value);
  return `${API_URL}${path}?${query}`;
}

/** A change in the admin panel shows on the site within a minute. */
async function read<T>(address: string): Promise<T> {
  const response = await fetch(address, { next: { revalidate: 60 } });
  if (!response.ok) throw new Error(`Django returned ${response.status}`);
  return response.json();
}

export const getSite = (lang: Lang, topic?: string) => read<Site>(url("/site/", { lang, topic }));

export const getPosts = (kind: Kind, lang: Lang, topic?: string, page?: string) =>
  read<PostPage>(url("/posts/", { kind, lang, topic, page }));

export async function getPost(slug: string, lang: Lang, preview?: string): Promise<FullPost | null> {
  const address = url(`/posts/${encodeURIComponent(slug)}/`, { lang, preview });
  const response = await fetch(address, preview ? { cache: "no-store" } : { next: { revalidate: 60 } });
  if (response.status === 404) return null;
  if (!response.ok) throw new Error(`Django returned ${response.status}`);
  return response.json();
}

export type NewMessage = { name: string; contact: string; text: string };

export async function sendMessage(message: NewMessage, ip: string): Promise<number> {
  const response = await fetch(`${API_URL}/messages/`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Forwarded-For": ip },
    body: JSON.stringify(message),
    cache: "no-store",
  });
  return response.status;
}
