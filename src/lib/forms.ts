import "server-only";
import { refresh } from "next/cache";
import { redirect } from "next/navigation";
import { call, dropKey, type Answer, type Errors } from "./account";
import { ACCOUNT, type Lang } from "./copy";

export type FormState = {
  errors: Errors;
  /** Keeps what was typed when there's an error. A password is never sent back. */
  values?: Record<string, string>;
  /** What was done: "saved", "sent" */
  done?: string;
  /** The email code was sent and now has to be entered */
  step?: "code";
};

const SECRET = new Set(["password", "current", "code"]);

export function read(form: FormData) {
  const values: Record<string, string> = {};
  for (const [name, value] of form) {
    // Names starting with $ are React's own fields.
    if (typeof value === "string" && !name.startsWith("$")) values[name] = SECRET.has(name) ? value : value.trim();
  }
  return { values, lang: (values.lang === "en" ? "en" : "uz") as Lang };
}

export const keep = (values: Record<string, string>) =>
  Object.fromEntries(Object.entries(values).filter(([name]) => !SECRET.has(name)));

export const refused = (errors: Errors, values: Record<string, string>): FormState => ({ errors, values: keep(values) });

/** If Django doesn't answer, the page doesn't crash: the form says it failed. */
export async function ask<T = undefined>(...args: Parameters<typeof call>): Promise<Answer<T>> {
  try {
    return await call<T>(...args);
  } catch (error) {
    console.error(error);
    return { status: 503, errors: { form: "failed" } };
  }
}

/** Sends the visitor to the sign-in page when the key has expired. */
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
 * For the forms in settings and comments: returns the error, or renders the page with the new values.
 * `stay`: doesn't leave the page even if the key has expired, so the typed text isn't lost.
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
