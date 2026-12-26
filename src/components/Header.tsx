import Link from "next/link";
import { getMe } from "@/lib/account";
import { accountCopy } from "@/lib/accountCopy";
import { getSite } from "@/lib/api";
import { ACCOUNT, copy, otherLang, PATHS, type Lang, type Section } from "@/lib/copy";
import { Avatar } from "./account/Avatar";
import { getTheme } from "./Shell";
import { ThemeSwitch } from "./ThemeSwitch";

type Props = { lang: Lang; section?: Section; alternate?: string };

/** The page opens even if Django doesn't answer, it just shows "Sign in". */
const signedIn = () => getMe().catch(() => null);

export async function Header({ lang, section = "home", alternate }: Props) {
  const [{ profile, projects, discussions, courses, quizzes, programs, tasks }, me] = await Promise.all([getSite(lang), signedIn()]);
  const t = copy[lang];
  const other = otherLang(lang);
  // The owner sees the community link before the first topic is out.
  const shown = {
    projects: projects.length > 0,
    article: true,
    news: true,
    course: courses.length > 0,
    quiz: quizzes.length > 0,
    program: programs.length > 0,
    contribute: tasks.length > 0,
    discussion: discussions.length > 0 || me?.staff,
  };
  const sections = (["projects", "article", "news", "course", "quiz", "program", "contribute", "discussion"] as const).filter((s) => shown[s]);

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
        {me ? (
          <Link className="top-me" href={ACCOUNT[lang].settings} title={accountCopy[lang].myAccount}>
            <Avatar name={me.name} src={me.avatar} />
            <span className="hidden">{accountCopy[lang].myAccount}</span>
          </Link>
        ) : (
          <Link href={ACCOUNT[lang].login}>{accountCopy[lang].login}</Link>
        )}
      </div>
    </header>
  );
}
