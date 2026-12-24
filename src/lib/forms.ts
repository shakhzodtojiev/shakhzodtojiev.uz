import "server-only";
import { refresh } from "next/cache";
import { redirect } from "next/navigation";
import { call, dropKey, type Answer, type Errors } from "./account";
import { ACCOUNT, type Lang } from "./copy";

export type FormState = {
  errors: Errors;
  /** Xato chiqsa, yozilgan matn yo'qolmaydi. Parol hech qachon qaytmaydi. */
  values?: Record<string, string>;
  /** Nima bajarilgani: "saved", "sent" */
  done?: string;
  /** Email kodi yuborilgan, endi uni kiritish kerak */
  step?: "code";
};

const SECRET = new Set(["password", "current", "code"]);

export function read(form: FormData) {
  const values: Record<string, string> = {};
  for (const [name, value] of form) {
    // $ bilan boshlanadiganlari React'ning o'z maydonlari.
    if (typeof value === "string" && !name.startsWith("$")) values[name] = SECRET.has(name) ? value : value.trim();
  }
  return { values, lang: (values.lang === "en" ? "en" : "uz") as Lang };
}

export const keep = (values: Record<string, string>) =>
  Object.fromEntries(Object.entries(values).filter(([name]) => !SECRET.has(name)));

export const refused = (errors: Errors, values: Record<string, string>): FormState => ({ errors, values: keep(values) });

/** Django javob bermasa, sahifa yiqilmaydi: forma "bajarilmadi" deydi. */
export async function ask<T = undefined>(...args: Parameters<typeof call>): Promise<Answer<T>> {
  try {
    return await call<T>(...args);
  } catch (error) {
    console.error(error);
    return { status: 503, errors: { form: "failed" } };
  }
}

/** Kalit eskirgan bo'lsa, kirish sahifasiga qaytaradi. */
export async function askAs<T = undefined>(lang: Lang, ...args: Parameters<typeof call>): Promise<Answer<T>> {
  const answer = await ask<T>(...args);
  if (answer.status === 401) {
    await dropKey();
    redirect(ACCOUNT[lang].login);
  }
  return answer;
}

export const failed = ({ status, errors }: Answer<unknown>): Errors | undefined =>
  status < 300 ? undefined : Object.keys(errors).length ? errors : { form: "failed" };

/**
 * Sozlamalar va izohlardagi formalar: xatoni qaytaradi yoki sahifani yangi qiymatlar bilan chizadi.
 * `stay`: kalit eskirgan bo'lsa ham sahifadan chiqarmaydi, yozilgan matn yo'qolmaydi.
 */
export async function change(
  path: string,
  method: string,
  form: FormData,
  body?: Record<string, unknown>,
  stay = false,
): Promise<FormState> {
  const { values, lang } = read(form);
  const answer = stay ? await ask(path, { method, body }) : await askAs(lang, path, { method, body });
  const known: Record<number, Errors> = { 401: { form: "signedOut" }, 404: { form: "gone" } };
  const errors = known[answer.status] ?? failed(answer);
  if (errors) return refused(errors, values);
  refresh();
  return { errors: {}, done: "saved" };
}
