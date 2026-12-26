import "server-only";
import { cookies, headers } from "next/headers";
import { cache } from "react";
import type { Lang } from "./copy";

const API_URL = process.env.DJANGO_API_URL ?? "http://localhost:8000/api/v1";

export const KEY_COOKIE = "account_key";
const KEY_DAYS = 90;

export const PROVIDERS = ["google", "telegram", "github"] as const;
export type Provider = (typeof PROVIDERS)[number];
export type Method = Provider | "email";

export type Member = {
  username: string;
  name: string;
  avatar: string | null;
  work: string;
  city: string;
  about: string;
  website: string;
  telegram: string;
  github: string;
  public: boolean;
  joined: string;
  owner: boolean;
};

export type Me = Member & {
  /** Agreed to show quiz results in the ranking and on the profile */
  ranked: boolean;
  email: string;
  staff: boolean;
  /** The name shown on comments, null if it isn't set yet */
  shown_name: string | null;
  /** The admin panel address, sent only to an admin */
  admin: string | null;
  has_password: boolean;
  identities: Partial<Record<Method, string>>;
};

export type Device = { id: number; device: string; created_at: string; seen_at: string; current: boolean };

/** Errors arrive as codes, not text: { username: "taken" }. The wording is in accountCopy.ts. */
export type Errors = Record<string, string>;
export type Answer<T> = { status: number; data?: T; errors: Errors };

type Call = { method?: string; body?: Record<string, unknown> | FormData; key?: string | null };

export const getKey = async () => (await cookies()).get(KEY_COOKIE)?.value;

/** A request to Django. With `key: null` it isn't made on behalf of the signed-in account. */
export async function call<T>(path: string, { method = "GET", body, key }: Call = {}): Promise<Answer<T>> {
  const token = key === null ? undefined : (key ?? (await getKey()));
  const send = new Headers({ "X-Forwarded-For": (await headers()).get("x-real-ip") ?? "0.0.0.0" });
  if (token) send.set("Authorization", `Bearer ${token}`);
  if (body && !(body instanceof FormData)) send.set("Content-Type", "application/json");

  const response = await fetch(API_URL + path, {
    method,
    headers: send,
    body: body instanceof FormData ? body : body && JSON.stringify(body),
    cache: "no-store",
  });
  if (response.status >= 500) throw new Error(`Django returned ${response.status}: ${path}`);
  if (response.status === 429) return { status: 429, errors: { form: "tooMany" } };
  const text = await response.text();
  const data = text ? JSON.parse(text) : undefined;
  return { status: response.status, data, errors: response.status === 400 ? (data?.errors ?? { form: "failed" }) : {} };
}

/** The signed-in member, or null when signed out or the key has expired. */
export const getMe = cache(async (): Promise<Me | null> => {
  if (!(await getKey())) return null;
  const { status, data } = await call<Me>("/me/");
  return status === 200 ? data! : null;
});

export const getMember = cache(async (username: string): Promise<Member | null> => {
  const { status, data } = await call<Member>(`/members/${encodeURIComponent(username)}/`, { key: null });
  return status === 200 ? data! : null;
});

export type Score = { slug: string; title: string; lang: Lang; first: number; best: number; total: number; last_at: string };
type Scores = { items: Score[]; points: number };

/** `place` is null outside the ranking. */
export const getMyScores = async (lang: Lang) => (await call<Scores & { place: number | null }>(`/me/scores/?lang=${lang}`)).data;

export async function getScores(username: string, lang: Lang) {
  const { status, data } = await call<Scores>(`/members/${encodeURIComponent(username)}/scores/?lang=${lang}`, { key: null });
  return status === 200 ? data : undefined;
}

export type Ranked = {
  place: number;
  author: { name: string | null; avatar: string | null; username: string | null };
  points: number;
  quizzes: number;
};

/** `most` is how many points there are to get. */
export const getRanking = async () =>
  (await call<{ items: Ranked[]; most: number }>("/ranking/", { key: null })).data ?? { items: [], most: 0 };

export const getDevices = async () => (await call<Device[]>("/me/sessions/")).data ?? [];

/** The sign-in methods that have keys. */
export const getMethods = async () =>
  (await call<Record<Method, boolean>>("/options/", { key: null })).data ?? { email: false, google: false, telegram: false, github: false };

async function cookieOptions() {
  const secure = (await headers()).get("x-forwarded-proto") === "https";
  return { httpOnly: true, sameSite: "lax", path: "/", secure } as const;
}

export async function saveKey(key: string) {
  (await cookies()).set(KEY_COOKIE, key, { ...(await cookieOptions()), maxAge: KEY_DAYS * 24 * 3600 });
}

export async function dropKey() {
  (await cookies()).delete(KEY_COOKIE);
}

type Flow = "login_flow" | "login_next" | "code_flow";

/** A started sign-in (a provider or an email code) is tied to this browser and expires in 10 minutes. */
export async function saveFlow(name: Flow, value: string) {
  (await cookies()).set(name, value, { ...(await cookieOptions()), maxAge: 600 });
}

export async function takeFlow(name: Flow, drop = true) {
  const jar = await cookies();
  const value = jar.get(name)?.value ?? "";
  if (drop) jar.delete(name);
  return value;
}

const BROWSERS: [RegExp, string][] = [
  [/YaBrowser/, "Yandex Browser"],
  [/Edg/, "Edge"],
  [/OPR/, "Opera"],
  [/SamsungBrowser/, "Samsung Internet"],
  [/Firefox|FxiOS/, "Firefox"],
  [/Chrome|CriOS/, "Chrome"],
  [/Safari/, "Safari"],
];
const SYSTEMS: [RegExp, string][] = [
  [/iPhone/, "iPhone"],
  [/iPad/, "iPad"],
  [/Android/, "Android"],
  [/Windows/, "Windows"],
  [/Mac OS X/, "Mac"],
  [/Linux/, "Linux"],
];

/** A name like "Chrome, Mac", shown in the list of devices. */
export async function deviceName() {
  const agent = (await headers()).get("user-agent") ?? "";
  const find = (list: [RegExp, string][]) => list.find(([pattern]) => pattern.test(agent))?.[1];
  return [find(BROWSERS), find(SYSTEMS)].filter(Boolean).join(", ");
}
