"use client";

import { accountCopy } from "@/lib/accountCopy";
import type { Lang } from "@/lib/copy";
import { Field, Submit, useForm } from "./AccountForm";

/**
 * Sending a code by email and checking it, two steps of one form.
 * With `email` given (in settings), the code goes only to that address.
 */
export function EmailSteps({ lang, email }: { lang: Lang; email?: string }) {
  const t = accountCopy[lang];
  const { state } = useForm();

  if (state.step !== "code")
    return (
      <>
        <p className="entry-lead">{email ? t.emailNotConfirmed : t.codeText}</p>
        {!email && <Field name="email" type="email" label={t.email} autoComplete="email" limit={254} required />}
        <Submit kind={email ? "quiet" : "main"} name="do" value="send">
          {t.codeSend}
        </Submit>
      </>
    );

  const address = email ?? state.values?.email ?? "";
  return (
    <>
      <input type="hidden" name="email" value={address} />
      <Field
        name="code"
        label={t.code}
        hint={t.codeSent(address)}
        inputMode="numeric"
        autoComplete="one-time-code"
        limit={7}
        required
        autoFocus
      />
      <div className="actions">
        <Submit name="do" value="check">
          {t.codeCheck}
        </Submit>
        <Submit kind="link" name="do" value="send">
          {t.codeAgain}
        </Submit>
        {!email && (
          <Submit kind="link" name="do" value="back">
            {t.otherEmail}
          </Submit>
        )}
      </div>
    </>
  );
}
