import type { Metadata } from "next";
import { getSite } from "./api";
import { PATHS, SITE_URL, type Lang } from "./copy";

export async function siteMetadata(lang: Lang): Promise<Metadata> {
  const { profile } = await getSite(lang);
  const title = `${profile.name}, ${profile.title}`;
  return {
    metadataBase: new URL(SITE_URL),
    title,
    description: profile.intro,
    alternates: {
      canonical: PATHS[lang],
      languages: { uz: PATHS.uz, en: PATHS.en, "x-default": PATHS.uz },
    },
    openGraph: { title, description: profile.intro, url: PATHS[lang], type: "profile", images: ["/shakhzod.jpg"] },
  };
}
