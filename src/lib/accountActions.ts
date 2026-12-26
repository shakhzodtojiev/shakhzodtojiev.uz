"use server";

import { refresh } from "next/cache";
import { redirect } from "next/navigation";
import { deviceName, dropKey, PROVIDERS, saveFlow, saveKey, takeFlow, type Provider } from "./account";
import { ACCOUNT, backTo, PATHS, safeNext, type Lang } from "./copy";
import { ask, askAs, change, failed, keep, read, refused, type FormState } from "./forms";

type Entered = { key: string; new?: boolean };

/** Someone who signed in from an article or a quiz returns there, everyone else goes to settings, where their profile and the sign-out button are. */
async function enter({ key, new: isNew }: Entered, lang: Lang, next?: string): Promise<never> {
  await saveKey(key);
  const back = safeNext(next);
  if (back) redirect(backTo(back));
  redirect(ACCOUNT[lang].settings + (isNew ? "?new" : ""));
}

export async function login(_: FormState, form: FormData): Promise<FormState> {
  const { values, lang } = read(form);
  const body = { login: values.login, password: values.password, device: await deviceName() };
  const answer = await ask<Entered>("/login/", { method: "POST", body, key: null });
  const errors = failed(answer);
  return errors ? refused(errors, values) : enter(answer.data!, lang, values.next);
}

export async function signup(_: FormState, form: FormData): Promise<FormState> {
  const { values, lang } = read(form);
  // A field people can't see. Only spam bots fill it in.
  if (values.website) return refused({ form: "failed" }, values);
  const { name, username, email, password } = values;
  const body = { name, username, email, password, device: await deviceName() };
  const answer = await ask<Entered>("/signup/", { method: "POST", body, key: null });
  const errors = failed(answer);
  return errors ? refused(errors, values) : enter({ ...answer.data!, new: true }, lang, values.next);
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
  await saveFlow("login_next", safeNext(values.next) ?? "");
  await saveFlow("login_flow", `${lang}:${answer.data!.flow}`);
  redirect(answer.data!.url);
}

/** Sign-in by email. `do` comes from the pressed button: send a code, check it or change the email. */
export async function emailLogin(_: FormState, form: FormData): Promise<FormState> {
  const { values, lang } = read(form);
  if (values.do === "back") return { errors: {}, values: keep(values) };

  if (values.do === "check") {
    const body = { flow: await takeFlow("code_flow", false), code: values.code, device: await deviceName() };
    const answer = await ask<Entered>("/code/confirm/", { method: "POST", body, key: null });
    const errors = failed(answer);
    if (errors) return { ...refused(errors, values), step: "code" };
    await takeFlow("code_flow");
    return enter(answer.data!, lang, values.next);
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

export async function saveProfile(_: FormState, form: FormData): Promise<FormState> {
  const { name, work, city, about, website, telegram, github, public: shown } = read(form).values;
  return change("/me/", "PATCH", form, { name, work, city, about, website, telegram, github, public: shown === "on" });
}

export async function saveRanked(_: FormState, form: FormData): Promise<FormState> {
  return change("/me/", "PATCH", form, { ranked: read(form).values.ranked === "on" });
}

export async function removeScores(_: FormState, form: FormData): Promise<FormState> {
  return change("/me/scores/", "DELETE", form);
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

/** `do` comes from the button itself: "connect:telegram" or "disconnect:github". */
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

/** Confirming the email in settings: the same two steps, only for your own email. */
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
