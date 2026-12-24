import type { Metadata } from "next";
import { connection } from "next/server";
import { otherLang, SITE_URL, type Lang } from "@/lib/copy";
import { PRIVACY, privacy } from "@/lib/privacy";
import { Footer } from "./Footer";
import { Header } from "./Header";
import { Markdown } from "./Markdown";

export const privacyMetadata = (lang: Lang): Metadata => ({
  metadataBase: new URL(SITE_URL),
  title: `${privacy[lang].title}, shakhzodtojiev.uz`,
  description: privacy[lang].lead,
  alternates: { canonical: PRIVACY[lang], languages: { ...PRIVACY, "x-default": PRIVACY.uz } },
});

export async function PrivacyPage({ lang }: { lang: Lang }) {
  await connection();
  const { title, lead, updated, text } = privacy[lang];
  return (
    <>
      <Header lang={lang} alternate={PRIVACY[otherLang(lang)]} />
      <main className="reading" id="main">
        <h1>{title}</h1>
        <p className="reading-lead">{lead}</p>
        <Markdown text={text} />
        <p className="meta">{updated}</p>
      </main>
      <div className="band">
        <Footer lang={lang} />
      </div>
    </>
  );
}
