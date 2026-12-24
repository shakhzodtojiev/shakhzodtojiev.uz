"use client";

import { useRef, useState } from "react";
import { saveAvatar } from "@/lib/accountActions";
import { accountCopy } from "@/lib/accountCopy";
import type { Lang } from "@/lib/copy";
import { AccountForm, PickFile, Submit } from "./AccountForm";
import { Avatar } from "./Avatar";

const SIDE = 1024;
const MAX_BYTES = 5 * 1024 * 1024;
const READY = ["image/jpeg", "image/png", "image/webp"];

/** Telefondagi katta rasm yuborishdan oldin kichrayadi: tez ketadi, HEIC va AVIF esa server ocha oladigan turga o'tadi. */
async function shrink(file: File) {
  const image = await createImageBitmap(file);
  const scale = Math.min(1, SIDE / Math.min(image.width, image.height));
  const canvas = document.createElement("canvas");
  canvas.width = Math.round(image.width * scale);
  canvas.height = Math.round(image.height * scale);
  canvas.getContext("2d")!.drawImage(image, 0, 0, canvas.width, canvas.height);
  // PNG shaffofligini saqlaydi, qolgani JPEG bo'ladi.
  const type = file.type === "image/png" || file.type === "image/webp" ? "image/webp" : "image/jpeg";
  const blob = await new Promise<Blob | null>((done) => canvas.toBlob(done, type, 0.9));
  if (!blob || (READY.includes(file.type) && file.size <= blob.size)) return file;
  return new File([blob], "avatar", { type: blob.type });
}

export function AvatarForm({ lang, name, src }: { lang: Lang; name: string; src: string | null }) {
  const t = accountCopy[lang];
  const input = useRef<HTMLInputElement>(null);
  const [problem, setProblem] = useState<string>();

  async function pick() {
    const field = input.current!;
    const file = field.files?.[0];
    if (!file) return;
    // Brauzer ocholmagan faylni server tekshiradi va sababini aytadi.
    const small = await shrink(file).catch(() => file);
    if (small.size > MAX_BYTES) {
      field.value = "";
      setProblem("too_large");
      return;
    }
    setProblem(undefined);
    const list = new DataTransfer();
    list.items.add(small);
    field.files = list.files;
    field.form!.requestSubmit(field.form!.querySelector<HTMLButtonElement>('[value="save"]'));
  }

  return (
    <div className="photo">
      <Avatar name={name} src={src} alt={t.avatarOf(name)} />
      <AccountForm lang={lang} action={saveAvatar} done={{ saved: t.saved }}>
        <div className="actions">
          <PickFile input={input} name="avatar" label={t.photoPick} onPick={pick} problem={problem} />
          {/* JavaScript'siz ham ishlaydi, u bor joyda rasm tanlangan zahoti ketadi. */}
          <noscript>
            <button type="submit" name="do" value="save">
              {t.photoSave}
            </button>
          </noscript>
          <button hidden type="submit" name="do" value="save" />
          {src && (
            <Submit kind="quiet" name="do" value="remove">
              {t.photoRemove}
            </Submit>
          )}
        </div>
      </AccountForm>
    </div>
  );
}
