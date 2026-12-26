import Link from "next/link";
import { copy, type Lang } from "@/lib/copy";

/** "Newer" and "Older" under a long list. */
export function Pages({ lang, path, topic, page, pages }: { lang: Lang; path: string; topic?: string; page: number; pages: number }) {
  if (pages < 2) return null;
  const t = copy[lang];
  const to = (n: number) => `${path}?${new URLSearchParams({ ...(topic && { topic }), page: String(n) })}`;
  return (
    <nav className="pages" aria-label={t.page(page, pages)}>
      {page > 1 && <Link href={to(page - 1)}>{t.newer}</Link>}
      <span>{t.page(page, pages)}</span>
      {page < pages && <Link href={to(page + 1)}>{t.older}</Link>}
    </nav>
  );
}
