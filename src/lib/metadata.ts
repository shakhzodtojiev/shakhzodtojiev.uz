import type { Metadata } from "next";
import { connection } from "next/server";
import { getSite } from "./api";
import { copy, PATHS, SITE_URL, type Lang, type Section } from "./copy";

export async function siteMetadata(lang: Lang, section: Section = "home"): Promise<Metadata> {
  // Django isn't running during the build.
  await connection();
  const { profile } = await getSite(lang);
  const title =
    section === "home" ? `${profile.name}, ${profile.title}` : `${copy[lang].sections[section]}, ${profile.name}`;
  return {
    metadataBase: new URL(SITE_URL),
    title,
    description: profile.intro,
    alternates: {
      canonical: PATHS[lang][section],
      languages: { uz: PATHS.uz[section], en: PATHS.en[section], "x-default": PATHS.uz[section] },
      types: { "application/rss+xml": "/feed.xml" },
    },
    openGraph: {
      title,
      description: profile.intro,
      url: PATHS[lang][section],
      type: section === "home" ? "profile" : "website",
      images: [profile.photo?.url ?? "/shakhzod.jpg"],
    },
  };
}
