import type { MetadataRoute } from "next";
import { SITE_URL } from "@/lib/copy";

export default function sitemap(): MetadataRoute.Sitemap {
  const languages = { uz: SITE_URL, en: `${SITE_URL}/en` };
  return Object.values(languages).map((url) => ({ url, alternates: { languages } }));
}
