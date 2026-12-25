"use client";

import type { ReactNode } from "react";
import { addComment, editComment } from "@/lib/commentActions";
import { commentCopy } from "@/lib/commentCopy";
import type { Lang } from "@/lib/copy";
import { AccountForm, Field, Submit } from "../account/AccountForm";
import { useSay } from "./Said";

type Props = {
  lang: Lang;
  slug: string;
  /** The comment being replied to */
  parent?: number;
  /** The comment being edited and its current text */
  edit?: { id: number; text: string };
  /** For a form that can be closed: called when it's done and when it's cancelled */
  onClose?: () => void;
  children?: ReactNode;
};

/** One form for new comments, replies and edits. */
export function CommentForm({ lang, slug, parent, edit, onClose, children }: Props) {
  const t = commentCopy[lang];
  const say = useSay();
  const [before, after] = t.hint.split("```");
  const kind = edit ? "edit" : parent ? "reply" : "comment";

  function done() {
    say(t.said[kind]);
    onClose?.();
  }

  return (
    <AccountForm lang={lang} action={edit ? editComment : addComment} onDone={done}>
      <input type="hidden" name="slug" value={slug} />
      {parent && <input type="hidden" name="parent" value={parent} />}
      {edit && <input type="hidden" name="id" value={edit.id} />}
      <Field
        name="text"
        label={kind === "reply" ? t.replyLabel : t.label}
        hint={
          <>
            {before}
            <code>```</code>
            {after}
          </>
        }
        value={edit?.text}
        rows={kind === "reply" ? 3 : 4}
        required
        autoFocus={Boolean(onClose)}
      />
      <div className="actions">
        <Submit>{t.send[kind]}</Submit>
        {onClose && (
          <button type="button" className="link" onClick={onClose}>
            {t.cancel}
          </button>
        )}
      </div>
      {children}
    </AccountForm>
  );
}
