"use server";

import { headers } from "next/headers";
import { getKey } from "./account";
import { checkQuiz, type QuizResult } from "./api";
import type { Lang } from "./copy";

export type QuizState = {
  /** What the visitor picked: question number and the place of the answer */
  answers: Record<string, number>;
  missing: string[];
  result?: QuizResult;
  problem?: "tooMany" | "failed";
};

/**
 * The form says which quiz it is in hidden fields. Binding them to the action instead
 * sends the Next.js 16.5.3 server into an endless loop when the browser has no JavaScript.
 */
export async function submitQuiz(_: QuizState, form: FormData): Promise<QuizState> {
  const read = (name: string) => String(form.get(name) ?? "");
  const lang: Lang = read("lang") === "en" ? "en" : "uz";
  const quiz = { slug: read("slug"), lang, preview: read("preview") };
  const ids = form.getAll("question").map(String);
  const answers: Record<string, number> = {};
  for (const id of ids) if (/^\d$/.test(read(`q${id}`))) answers[id] = Number(read(`q${id}`));

  const ip = (await headers()).get("x-real-ip") ?? "0.0.0.0";
  try {
    const { status, result, missing } = await checkQuiz(quiz, answers, ip, await getKey());
    if (result) return { answers, missing: [], result };
    // A question that isn't on this page means the quiz was changed in the meantime.
    if (missing.length && missing.every((id) => ids.includes(id) && !(id in answers))) return { answers, missing };
    return { answers, missing: [], problem: status === 429 ? "tooMany" : "failed" };
  } catch (error) {
    console.error(error);
    return { answers, missing: [], problem: "failed" };
  }
}
