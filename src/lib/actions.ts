"use server";

import { headers } from "next/headers";
import { sendMessage } from "./api";

type Field = "name" | "contact" | "text";
export type FormState = {
  result?: "sent" | "tooMany" | "failed";
  missing: Field[];
  values: Record<Field, string>;
};

export async function submitMessage(_: FormState, form: FormData): Promise<FormState> {
  const read = (field: string) => String(form.get(field) ?? "").trim();
  const values = { name: read("name"), contact: read("contact"), text: read("text") };
  const empty = { name: "", contact: "", text: "" };

  const missing = (Object.keys(values) as Field[]).filter((field) => !values[field]);
  if (missing.length) return { missing, values };

  // Odamga ko'rinmaydigan maydon. Uni faqat spam botlar to'ldiradi.
  if (read("website")) return { result: "sent", missing: [], values: empty };

  // Haqiqiy manzilni serverdagi nginx X-Real-IP'ga yozadi.
  const ip = (await headers()).get("x-real-ip") ?? "0.0.0.0";
  try {
    const status = await sendMessage(values, ip);
    if (status === 201) return { result: "sent", missing: [], values: empty };
    return { result: status === 429 ? "tooMany" : "failed", missing: [], values };
  } catch {
    return { result: "failed", missing: [], values };
  }
}
