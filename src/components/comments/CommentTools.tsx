"use client";

import { useEffect, useRef, useState } from "react";
import { dropComment } from "@/lib/commentActions";
import { commentCopy } from "@/lib/commentCopy";
import { COMMENTS_TITLE, type Lang } from "@/lib/copy";
import { AccountForm, Submit } from "../account/AccountForm";
import { CommentForm } from "./CommentForm";
import { useSay } from "./Said";

type Tool = "reply" | "edit" | "drop";

type Props = {
  lang: Lang;
  slug: string;
  id: number;
  name: string;
  /** The current text for editing, only on your own comment */
  text?: string;
  canReply: boolean;
  canHide: boolean;
};

/** The buttons under a comment. Pressing one opens the form for that action. */
export function CommentTools({ lang, slug, id, name, text, canReply, canHide }: Props) {
  const t = commentCopy[lang];
  const say = useSay();
  const [open, setOpen] = useState<Tool | null>(null);
  // A form that was opened once keeps its text when closed, and is cleared when cancelled.
  const [kept, setKept] = useState<Tool[]>([]);
  const buttons = useRef<Partial<Record<Tool, HTMLButtonElement | null>>>({});
  const mine = text !== undefined;

  function toggle(tool: Tool) {
    setOpen(open === tool ? null : tool);
    setKept((tools) => (tools.includes(tool) ? tools : [...tools, tool]));
  }

  function close(tool: Tool) {
    buttons.current[tool]?.focus();
    setOpen(null);
    setKept((tools) => tools.filter((other) => other !== tool));
  }

  const button = (tool: Tool, label: string) => (
    <button
      type="button"
      ref={(element) => {
        buttons.current[tool] = element;
      }}
      aria-expanded={open === tool}
      onClick={() => toggle(tool)}
    >
      {label}
      <span className="hidden">{t.to(name)}</span>
    </button>
  );

  return (
    <>
      <div className="comment-tools">
        {canReply && button("reply", t.reply)}
        {mine && button("edit", t.edit)}
        {(mine || canHide) && button("drop", mine ? t.remove : t.hide)}
      </div>
      {kept.includes("reply") && (
        <div hidden={open !== "reply"}>
          <CommentForm lang={lang} slug={slug} parent={id} onClose={() => close("reply")} />
        </div>
      )}
      {mine && kept.includes("edit") && (
        <div hidden={open !== "edit"}>
          <CommentForm lang={lang} slug={slug} edit={{ id, text }} onClose={() => close("edit")} />
        </div>
      )}
      {open === "drop" && (
        <AccountForm lang={lang} action={dropComment}>
          <input type="hidden" name="id" value={id} />
          <p className="comment-ask">{mine ? t.removeAsk : t.hideAsk}</p>
          <div className="actions">
            <Submit kind="danger">{mine ? t.removeDo : t.hideDo}</Submit>
            <button type="button" className="link" onClick={() => close("drop")}>
              {t.cancel}
            </button>
          </div>
          <Dropped id={id} onGone={() => say(mine ? t.said.remove : t.said.hide)} />
        </AccountForm>
      )}
    </>
  );
}

/** A deleted comment takes its buttons with it: the message is announced and focus moves to the comment next to it. */
function Dropped({ id, onGone }: { id: number; onGone: () => void }) {
  const here = useRef<HTMLSpanElement>(null);
  const gone = useRef(onGone);
  gone.current = onGone;

  useEffect(() => {
    const item = here.current?.closest("li");
    const places = [`comment-${id}`, item?.nextElementSibling?.id, item?.previousElementSibling?.id, COMMENTS_TITLE];
    const path = location.pathname;
    return () => {
      // After "Cancel" or a move to another page, the comment wasn't deleted.
      if (location.pathname !== path || document.querySelector(`#comment-${id} > .comment .comment-tools`)) return;
      gone.current();
      for (const place of places) {
        const element = place && document.getElementById(place);
        if (element) return element.focus({ preventScroll: true });
      }
    };
  }, [id]);

  return <span ref={here} hidden />;
}
