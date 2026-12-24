import type { Lang } from "./copy";

const API_URL = process.env.DJANGO_API_URL ?? "http://localhost:8000/api/v1";

export type Project = {
  id: number;
  name: string;
  summary: string;
  description: string;
  stack: string[];
  status: "live" | "open" | "building";
  units: number;
  repo_url: string;
  live_url: string;
};

export type Site = {
  profile: { name: string; title: string; intro: string; about: string };
  links: { label: string; url: string }[];
  projects: Project[];
};

/** Admin paneldagi o'zgarish saytda bir daqiqa ichida ko'rinadi. */
export async function getSite(lang: Lang): Promise<Site> {
  const response = await fetch(`${API_URL}/site/?lang=${lang}`, { next: { revalidate: 60 } });
  if (!response.ok) throw new Error(`Django ${response.status} qaytardi`);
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
