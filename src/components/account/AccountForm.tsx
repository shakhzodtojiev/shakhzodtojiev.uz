"use client";

import { createContext, useActionState, useContext, useEffect, useId, useRef, useState, type ReactNode, type RefObject } from "react";
import type { FormState } from "@/lib/forms";
import { accountCopy, errorText } from "@/lib/accountCopy";
import type { Lang } from "@/lib/copy";

type Action = (state: FormState, form: FormData) => Promise<FormState>;
type Shared = { lang: Lang; state: FormState; pending: boolean };

const Context = createContext<Shared | null>(null);
export const useForm = () => useContext(Context)!;

type FormProps = {
  lang: Lang;
  action: Action;
  children: ReactNode;
  /** Bajarilganda chiqadigan gap: { saved: "Saqlandi." } */
  done?: Record<string, string>;
  className?: string;
  /** Bajarilganda chaqiriladi, masalan formani yopish uchun */
  onDone?: () => void;
};

export function AccountForm({ lang, action, children, done, className = "", onDone }: FormProps) {
  const [state, submit, pending] = useActionState(action, { errors: {} });
  const form = useRef<HTMLFormElement>(null);

  // Xato chiqsa, kursor birinchi xato maydonga o'tadi.
  useEffect(() => {
    if (Object.keys(state.errors).length) form.current?.querySelector<HTMLElement>('[aria-invalid="true"]')?.focus();
    if (state.done) onDone?.();
  }, [state]);

  const message = errorText(lang, "form", state.errors.form) ?? (state.done && done?.[state.done]);
  return (
    <Context value={{ lang, state, pending }}>
      <form className={`form ${className}`} ref={form} action={submit} noValidate>
        <input type="hidden" name="lang" value={lang} />
        {children}
        <p className="form-result" role="status" data-result={state.errors.form ? "failed" : "sent"}>
          {!pending && message}
        </p>
      </form>
    </Context>
  );
}

type FieldProps = {
  name: string;
  label: string;
  type?: "text" | "email" | "password" | "url";
  value?: string;
  hint?: ReactNode;
  limit?: number;
  rows?: number;
  required?: boolean;
  autoComplete?: string;
  autoFocus?: boolean;
  inputMode?: "numeric" | "email" | "url";
  /** Oldida o'zgarmas matn turadi: "t.me/" */
  before?: string;
};

export function Field({ name, label, type = "text", value, hint, limit, rows, required, before, ...rest }: FieldProps) {
  const { lang, state } = useForm();
  const id = useId();
  const [shown, setShown] = useState(false);
  const error = errorText(lang, name, state.errors[name]);
  const secret = type === "password";
  const plain = secret || ["username", "login", "email", "telegram", "github", "website", "code"].includes(name);
  const props = {
    id,
    name,
    maxLength: limit,
    defaultValue: state.values?.[name] ?? value,
    autoCapitalize: plain ? "none" : undefined,
    spellCheck: plain ? false : undefined,
    "aria-required": required,
    "aria-invalid": Boolean(error),
    "aria-describedby": [error && `${id}-error`, hint && `${id}-hint`].filter(Boolean).join(" ") || undefined,
    ...rest,
  };

  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      {rows ? (
        <textarea rows={rows} {...props} />
      ) : before ? (
        <div className="prefixed">
          <span aria-hidden="true">{before}</span>
          <input type={type} {...props} />
        </div>
      ) : (
        <input type={secret && shown ? "text" : type} {...props} />
      )}
      {secret && (
        <label className="check show">
          <input type="checkbox" checked={shown} onChange={() => setShown(!shown)} />
          {accountCopy[lang].show}
          <span className="hidden">: {label}</span>
        </label>
      )}
      {error && (
        <p className="error" id={`${id}-error`}>
          {error}
        </p>
      )}
      {hint && (
        <p className="hint" id={`${id}-hint`}>
          {hint}
        </p>
      )}
    </div>
  );
}

export function Check({ name, label, checked }: { name: string; label: string; checked: boolean }) {
  const { state } = useForm();
  const value = state.values ? state.values[name] === "on" : checked;
  return (
    <label className="check">
      {/* Xatodan keyin ham odam qo'ygan belgi turadi. */}
      <input key={String(value)} type="checkbox" name={name} defaultChecked={value} />
      {label}
    </label>
  );
}

type SubmitProps = { children: ReactNode; kind?: "main" | "quiet" | "danger" | "link"; name?: string; value?: string };

/** Formaning birinchi tugmasi bo'lib turadi: maydonda Enter bosilsa, tasodifiy tugma bosilib ketmaydi. */
export const NoEnter = () => <button type="submit" disabled hidden />;

export function Submit({ children, kind = "main", name, value }: SubmitProps) {
  const { pending } = useForm();
  return (
    <button
      type="submit"
      className={kind}
      name={name}
      value={value}
      // disabled qilinsa, klaviatura kursori yo'qoladi. Ikkinchi bosish shunchaki o'tmaydi.
      aria-disabled={pending}
      onClick={(event) => pending && event.preventDefault()}
    >
      {children}
    </button>
  );
}

type PickProps = {
  input: RefObject<HTMLInputElement | null>;
  name: string;
  label: string;
  onPick: () => void;
  /** Yuborishdan oldin topilgan xato kodi */
  problem?: string;
};

/** Fayl tanlash tugmasi: klaviatura va ekran o'quvchi uchun oddiy fayl maydoni bo'lib qoladi. */
export function PickFile({ input, name, label, onPick, problem }: PickProps) {
  const { lang, state, pending } = useForm();
  const id = useId();
  const error = errorText(lang, name, problem ?? state.errors[name]);
  return (
    <div className="pick">
      <input
        ref={input}
        id={id}
        type="file"
        name={name}
        accept="image/*"
        onChange={onPick}
        disabled={pending}
        aria-invalid={Boolean(error)}
        aria-describedby={error ? `${id}-error` : undefined}
      />
      <label htmlFor={id}>{pending ? accountCopy[lang].sending : label}</label>
      {error && (
        <p className="error" id={`${id}-error`}>
          {error}
        </p>
      )}
    </div>
  );
}
