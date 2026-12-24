import "server-only";
import { cookies, headers } from "next/headers";
import { cache } from "react";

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
  email: string;
  staff: boolean;
  /** Izohlarda chiqadigan ism, hali qo'yilmagan bo'lsa null */
  shown_name: string | null;
  /** Admin panel manzili, faqat adminga keladi */
  admin: string | null;
  has_password: boolean;
  identities: Partial<Record<Method, string>>;
};

export type Device = { id: number; device: string; created_at: string; seen_at: string; current: boolean };

/** Xato matni emas, kodi keladi: { username: "taken" }. Matni accountCopy.ts da. */
export type Errors = Record<string, string>;
export type Answer<T> = { status: number; data?: T; errors: Errors };

type Call = { method?: string; body?: Record<string, unknown> | FormData; key?: string | null };

export const getKey = async () => (await cookies()).get(KEY_COOKIE)?.value;

/** Django'ga so'rov. `key: null` bo'lsa, kirilgan hisob nomidan emas. */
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
  if (response.status >= 500) throw new Error(`Django ${response.status} qaytardi: ${path}`);
  if (response.status === 429) return { status: 429, errors: { form: "tooMany" } };
  const text = await response.text();
  const data = text ? JSON.parse(text) : undefined;
  return { status: response.status, data, errors: response.status === 400 ? (data?.errors ?? { form: "failed" }) : {} };
}

/** Kirgan odam. Kirmagan yoki kaliti eskirgan bo'lsa, null. */
export const getMe = cache(async (): Promise<Me | null> => {
  if (!(await getKey())) return null;
  const { status, data } = await call<Me>("/me/");
  return status === 200 ? data! : null;
});

export const getMember = cache(async (username: string): Promise<Member | null> => {
  const { status, data } = await call<Member>(`/members/${encodeURIComponent(username)}/`, { key: null });
  return status === 200 ? data! : null;
});

export const getDevices = async () => (await call<Device[]>("/me/sessions/")).data ?? [];

/** Kalitlari qo'yilgan kirish usullari. */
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

/** Boshlangan kirish (tashqi xizmat yoki email kodi) shu brauzerga bog'lanadi va 10 daqiqada eskiradi. */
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

/** "Chrome, Mac" kabi nom, qurilmalar ro'yxatida ko'rinadi. */
export async function deviceName() {
  const agent = (await headers()).get("user-agent") ?? "";
  const find = (list: [RegExp, string][]) => list.find(([pattern]) => pattern.test(agent))?.[1];
  return [find(BROWSERS), find(SYSTEMS)].filter(Boolean).join(", ");
}
