import Link from "next/link";
import { getSite } from "@/lib/api";
import { copy, otherLang, PATHS, type Lang, type Section } from "@/lib/copy";
import { getTheme } from "./Shell";
import { ThemeSwitch } from "./ThemeSwitch";

export async function Header({ lang, section, alternate }: { lang: Lang; section: Section; alternate?: string }) {
  const { profile, projects } = await getSite(lang);
  const t = copy[lang];
  const other = otherLang(lang);
  const sections = (["projects", "article", "news"] as const).filter((s) => s !== "projects" || projects.length > 0);

  return (
    <header className="top">
      <Link className="brand" href={PATHS[lang].home}>
        {profile.name}
      </Link>
      <nav aria-label={t.menu}>
        {sections.map((s) => (
          <Link key={s} href={PATHS[lang][s]} aria-current={s === section ? "page" : undefined}>
            {t.sections[s]}
          </Link>
        ))}
        <Link href={`${PATHS[lang].home}#about`}>{t.about}</Link>
      </nav>
      <div className="top-tools">
        <ThemeSwitch lang={lang} initial={await getTheme()} />
        <a href={alternate ?? PATHS[other][section]} hrefLang={other} lang={other}>
          {t.language}
        </a>
      </div>
    </header>
  );
}
