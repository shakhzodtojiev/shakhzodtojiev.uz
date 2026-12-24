"use server";

import { refresh } from "next/cache";
import { redirect } from "next/navigation";
import {
  call,
  deviceName,
  dropKey,
  PROVIDERS,
  saveFlow,
  saveKey,
  takeFlow,
  type Answer,
  type Errors,
  type Provider,
} from "./account";
import { ACCOUNT, PATHS, type Lang } from "./copy";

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

function read(form: FormData) {
  const values: Record<string, string> = {};
  for (const [name, value] of form) {
    // $ bilan boshlanadiganlari React'ning o'z maydonlari.
    if (typeof value === "string" && !name.startsWith("$")) values[name] = SECRET.has(name) ? value : value.trim();
  }
  return { values, lang: (values.lang === "en" ? "en" : "uz") as Lang };
}

const keep = (values: Record<string, string>) =>
  Object.fromEntries(Object.entries(values).filter(([name]) => !SECRET.has(name)));

const refused = (errors: Errors, values: Record<string, string>): FormState => ({ errors, values: keep(values) });

/** Django javob bermasa, sahifa yiqilmaydi: forma "bajarilmadi" deydi. */
async function ask<T = undefined>(...args: Parameters<typeof call>): Promise<Answer<T>> {
  try {
    return await call<T>(...args);
  } catch (error) {
    console.error(error);
    return { status: 503, errors: { form: "failed" } };
  }
}

/** Kalit eskirgan bo'lsa, kirish sahifasiga qaytaradi. */
async function askAs<T = undefined>(lang: Lang, ...args: Parameters<typeof call>): Promise<Answer<T>> {
  const answer = await ask<T>(...args);
  if (answer.status === 401) {
    await dropKey();
    redirect(ACCOUNT[lang].login);
  }
  return answer;
}

const failed = ({ status, errors }: Answer<unknown>): Errors | undefined =>
  status < 300 ? undefined : Object.keys(errors).length ? errors : { form: "failed" };

type Entered = { key: string; new?: boolean };

/** Kirgan odam sozlamalariga o'tadi: u yerda profili, qurilmalari va chiqish tugmasi bor. */
async function enter({ key, new: isNew }: Entered, lang: Lang): Promise<never> {
  await saveKey(key);
  redirect(ACCOUNT[lang].settings + (isNew ? "?yangi" : ""));
}

export async function login(_: FormState, form: FormData): Promise<FormState> {
  const { values, lang } = read(form);
  const body = { login: values.login, password: values.password, device: await deviceName() };
  const answer = await ask<Entered>("/login/", { method: "POST", body, key: null });
  const errors = failed(answer);
  return errors ? refused(errors, values) : enter(answer.data!, lang);
}

export async function signup(_: FormState, form: FormData): Promise<FormState> {
  const { values, lang } = read(form);
  // Odamga ko'rinmaydigan maydon. Uni faqat spam botlar to'ldiradi.
  if (values.website) return refused({ form: "failed" }, values);
  const { name, username, email, password } = values;
  const body = { name, username, email, password, device: await deviceName() };
  const answer = await ask<Entered>("/signup/", { method: "POST", body, key: null });
  const errors = failed(answer);
  return errors ? refused(errors, values) : enter({ ...answer.data!, new: true }, lang);
}

export async function logout(form: FormData) {
  const { lang } = read(form);
  await ask("/logout/", { method: "POST" });
  await dropKey();
  redirect(PATHS[lang].home);
}

const isProvider = (name: string): name is Provider => (PROVIDERS as readonly string[]).includes(name);

export async function startProvider(_: FormState, form: FormData): Promise<FormState> {
  const { values, lang } = read(form);
  if (!isProvider(values.provider)) return refused({ form: "failed" }, {});
  const path = `/providers/${values.provider}/start/`;
  const answer = await ask<{ url: string; flow: string }>(path, { method: "POST", key: null });
  const errors = failed(answer);
  if (errors) return refused(errors, {});
  await saveFlow("login_flow", `${lang}:${answer.data!.flow}`);
  redirect(answer.data!.url);
}

/** Email orqali kirish. `do` bosilgan tugmadan keladi: kod yuborish, tekshirish yoki emailni o'zgartirish. */
export async function emailLogin(_: FormState, form: FormData): Promise<FormState> {
  const { values, lang } = read(form);
  if (values.do === "back") return { errors: {}, values: keep(values) };

  if (values.do === "check") {
    const body = { flow: await takeFlow("code_flow", false), code: values.code, device: await deviceName() };
    const answer = await ask<Entered>("/code/confirm/", { method: "POST", body, key: null });
    const errors = failed(answer);
    if (errors) return { ...refused(errors, values), step: "code" };
    await takeFlow("code_flow");
    return enter(answer.data!, lang);
  }

  const answer = await ask<{ flow: string }>("/code/", { method: "POST", body: { email: values.email, lang }, key: null });
  const errors = failed(answer);
  if (errors) return refused(errors, values);
  await saveFlow("code_flow", answer.data!.flow);
  return { errors: {}, step: "code", values: keep(values) };
}

export async function forgot(_: FormState, form: FormData): Promise<FormState> {
  const { values, lang } = read(form);
  if (!values.login) return refused({ login: "required" }, values);
  const answer = await ask("/forgot/", { method: "POST", body: { login: values.login, lang }, key: null });
  const errors = failed(answer);
  return errors ? refused(errors, values) : { errors: {}, done: "sent" };
}

export async function reset(_: FormState, form: FormData): Promise<FormState> {
  const { values, lang } = read(form);
  const { uid, token, password } = values;
  const body = { uid, token, password, device: await deviceName() };
  const answer = await ask<Entered>("/reset/", { method: "POST", body, key: null });
  const errors = failed(answer);
  return errors ? refused(errors, values) : enter(answer.data!, lang);
}

/** Sozlamalardagi formalar: xatoni qaytaradi yoki sahifani yangi qiymatlar bilan chizadi. */
async function change(path: string, method: string, form: FormData, body?: Record<string, unknown>): Promise<FormState> {
  const { values, lang } = read(form);
  const errors = failed(await askAs(lang, path, { method, body }));
  if (errors) return refused(errors, values);
  refresh();
  return { errors: {}, done: "saved" };
}

export async function saveProfile(_: FormState, form: FormData): Promise<FormState> {
  const { name, work, city, about, website, telegram, github, public: shown } = read(form).values;
  return change("/me/", "PATCH", form, { name, work, city, about, website, telegram, github, public: shown === "on" });
}

export async function saveAvatar(_: FormState, form: FormData): Promise<FormState> {
  const { lang, values } = read(form);
  if (values.do === "remove") return change("/me/avatar/", "DELETE", form);
  const file = form.get("avatar");
  if (!(file instanceof File) || !file.size) return refused({ avatar: "required" }, {});
  const body = new FormData();
  body.set("avatar", file);
  const errors = failed(await askAs(lang, "/me/avatar/", { method: "PUT", body }));
  if (errors) return refused(errors, {});
  refresh();
  return { errors: {}, done: "saved" };
}

export async function saveAccount(_: FormState, form: FormData): Promise<FormState> {
  const { username, email, current } = read(form).values;
  return change("/me/account/", "PATCH", form, { username, email, current });
}

export async function savePassword(_: FormState, form: FormData): Promise<FormState> {
  const { password, current } = read(form).values;
  return change("/me/password/", "POST", form, { password, current });
}

/** `do` tugmaning o'zidan keladi: "connect:telegram" yoki "disconnect:github". */
export async function changeMethod(_: FormState, form: FormData): Promise<FormState> {
  const { values, lang } = read(form);
  const [what, provider] = (values.do ?? "").split(":");
  if (!isProvider(provider)) return refused({ form: "failed" }, {});
  const path = `/me/connect/${provider}/`;
  const body = { current: values.current };
  if (what === "disconnect") return change(path, "DELETE", form, body);
  const answer = await askAs<{ url: string; flow: string }>(lang, path, { method: "POST", body });
  const errors = failed(answer);
  if (errors) return refused(errors, {});
  await saveFlow("login_flow", `${lang}:${answer.data!.flow}`);
  redirect(answer.data!.url);
}

/** Sozlamalardagi emailni tasdiqlash: shu ikki qadam, faqat o'z emailiga. */
export async function confirmEmail(_: FormState, form: FormData): Promise<FormState> {
  const { values, lang } = read(form);
  if (values.do === "check") {
    const body = { flow: await takeFlow("code_flow", false), code: values.code };
    const state = await change("/me/code/confirm/", "POST", form, body);
    return state.done ? state : { ...state, step: "code" };
  }
  const answer = await askAs<{ flow: string }>(lang, "/me/code/", { method: "POST", body: { lang } });
  const errors = failed(answer);
  if (errors) return refused(errors, {});
  await saveFlow("code_flow", answer.data!.flow);
  return { errors: {}, step: "code" };
}

export async function endSession(_: FormState, form: FormData): Promise<FormState> {
  const id = Number(read(form).values.id);
  return change(id ? `/me/sessions/${id}/` : "/me/sessions/", "DELETE", form);
}

export async function removeAccount(_: FormState, form: FormData): Promise<FormState> {
  const { values, lang } = read(form);
  const errors = failed(await askAs(lang, "/me/remove/", { method: "POST", body: { current: values.current } }));
  if (errors) return refused(errors, {});
  await dropKey();
  redirect(PATHS[lang].home);
}
