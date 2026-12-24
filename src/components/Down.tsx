"use client";

import { copy, type Lang } from "@/lib/copy";

export function Down({ lang }: { lang: Lang }) {
  const t = copy[lang];
  return (
    <main className="notice" id="main">
      <h1>{t.down}</h1>
      <p>{t.downText}</p>
      <button type="button" onClick={() => location.reload()}>
        {t.reload}
      </button>
    </main>
  );
}
