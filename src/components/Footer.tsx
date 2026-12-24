import Link from "next/link";
import { getSite } from "@/lib/api";
import type { Lang } from "@/lib/copy";
import { PRIVACY, privacy } from "@/lib/privacy";

export async function Footer({ lang }: { lang: Lang }) {
  const { profile, links } = await getSite(lang);
  return (
    <footer className="foot">
      <p>{profile.name}</p>
      <ul>
        {links.map((link) => (
          <li key={link.url}>
            <a href={link.url} rel="me">
              {link.label}
            </a>
          </li>
        ))}
        <li>
          <Link href={PRIVACY[lang]}>{privacy[lang].title}</Link>
        </li>
        <li>
          <a href="/feed.xml">RSS</a>
        </li>
      </ul>
    </footer>
  );
}
