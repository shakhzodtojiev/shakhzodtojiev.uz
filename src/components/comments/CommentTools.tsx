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
  /** Tahrirlash uchun hozirgi matn, faqat o'z izohida */
  text?: string;
  canReply: boolean;
  canHide: boolean;
};

/** Izoh tagidagi tugmalar. Bittasi bosilsa, o'sha amalning formasi ochiladi. */
export function CommentTools({ lang, slug, id, name, text, canReply, canHide }: Props) {
  const t = commentCopy[lang];
  const say = useSay();
  const [open, setOpen] = useState<Tool | null>(null);
  // Bir marta ochilgan forma yopilsa ham yozilgan matni bilan turadi, bekor qilinsa tozalanadi.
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

/** Izoh o'chgach, uning tugmalari ham yo'qoladi: xabar aytiladi, kursor esa yonidagi izohga o'tadi. */
function Dropped({ id, onGone }: { id: number; onGone: () => void }) {
  const here = useRef<HTMLSpanElement>(null);
  const gone = useRef(onGone);
  gone.current = onGone;

  useEffect(() => {
    const item = here.current?.closest("li");
    const places = [`izoh-${id}`, item?.nextElementSibling?.id, item?.previousElementSibling?.id, COMMENTS_TITLE];
    const path = location.pathname;
    return () => {
      // "Bekor qilish" bosilsa yoki boshqa sahifaga o'tilsa, izoh o'chmagan bo'ladi.
      if (location.pathname !== path || document.querySelector(`#izoh-${id} > .comment .comment-tools`)) return;
      gone.current();
      for (const place of places) {
        const element = place && document.getElementById(place);
        if (element) return element.focus({ preventScroll: true });
      }
    };
  }, [id]);

  return <span ref={here} hidden />;
}
