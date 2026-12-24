import { copy, PATHS, type Lang } from "@/lib/copy";

export function Missing({ lang }: { lang: Lang }) {
  const t = copy[lang];
  return (
    <main className="notice" id="main">
      <h1>{t.missing}</h1>
      <p>{t.missingText}</p>
      <a className="cta" href={PATHS[lang].home}>
        {t.goHome}
      </a>
    </main>
  );
}
