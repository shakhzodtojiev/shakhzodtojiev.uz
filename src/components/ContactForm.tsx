"use client";

import { useActionState, useEffect, useRef } from "react";
import { submitMessage, type FormState } from "@/lib/actions";
import { copy, type Lang } from "@/lib/copy";

const initial: FormState = { missing: [], values: { name: "", contact: "", text: "" } };

export function ContactForm({ lang }: { lang: Lang }) {
  const t = copy[lang];
  const [state, action, pending] = useActionState(submitMessage, initial);
  const form = useRef<HTMLFormElement>(null);

  // Xato chiqsa, kursor birinchi to'ldirilmagan maydonga o'tadi.
  useEffect(() => {
    if (state.missing.length) form.current?.querySelector<HTMLElement>('[aria-invalid="true"]')?.focus();
  }, [state]);

  function field(name: "name" | "contact" | "text", limit: number, error: string, autoComplete?: string) {
    const missing = state.missing.includes(name);
    const props = {
      id: name,
      name,
      maxLength: limit,
      defaultValue: state.values[name],
      autoComplete,
      "aria-required": true,
      "aria-invalid": missing,
      "aria-describedby": missing ? `${name}-error` : undefined,
    };
    return (
      <div className="field">
        <label htmlFor={name}>{t[name]}</label>
        {name === "text" ? <textarea rows={5} {...props} /> : <input type="text" {...props} />}
        {missing && (
          <p className="error" id={`${name}-error`}>
            {error}
          </p>
        )}
      </div>
    );
  }

  return (
    <form className="form" ref={form} action={action} noValidate>
      <span className="port" aria-hidden="true" />
      <div className="field-row">
        {field("name", 80, t.nameMissing, "name")}
        {field("contact", 120, t.contactMissing)}
      </div>
      {field("text", 3000, t.textMissing)}
      <div className="trap" aria-hidden="true">
        <label htmlFor="website">Website</label>
        <input id="website" name="website" type="text" tabIndex={-1} autoComplete="off" />
      </div>
      <button type="submit" disabled={pending}>
        {pending ? t.sending : t.send}
      </button>
      <p className="form-result" role="status" data-result={state.result}>
        {state.result && !pending && t[state.result]}
      </p>
    </form>
  );
}
