"use server";

import { change, read, type FormState } from "./forms";

export async function addComment(_: FormState, form: FormData): Promise<FormState> {
  const { slug, text, parent } = read(form).values;
  return change(`/posts/${encodeURIComponent(slug)}/comments/`, "POST", form, { text, parent }, true);
}

const path = (form: FormData) => `/comments/${Number(read(form).values.id) || 0}/`;

export async function editComment(_: FormState, form: FormData): Promise<FormState> {
  return change(path(form), "PATCH", form, { text: read(form).values.text }, true);
}

/** Deletes your own comment. For an admin, hides someone else's. */
export async function dropComment(_: FormState, form: FormData): Promise<FormState> {
  return change(path(form), "DELETE", form, undefined, true);
}
