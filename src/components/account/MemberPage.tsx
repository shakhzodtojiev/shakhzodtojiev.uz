import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { getMe, getMember } from "@/lib/account";
import { accountCopy } from "@/lib/accountCopy";
import { ACCOUNT, formatDate, otherLang, type Lang } from "@/lib/copy";
import { Avatar } from "./Avatar";
import { Frame, privateMetadata } from "./EntryPages";

type Props = { params: Promise<{ username: string }> };

/** A member's public profile. Only its owner sees a hidden one. */
export function memberRoute(lang: Lang) {
  const t = accountCopy[lang];

  async function find({ params }: Props) {
    const username = decodeURIComponent((await params).username);
    const [member, me] = await Promise.all([getMember(username), getMe()]);
    const mine = me?.username.toLowerCase() === username.toLowerCase();
    return { member: mine ? me : (member ?? notFound()), mine };
  }

  // Members write their profiles themselves, so they are kept out of search engines.
  const generateMetadata = async (props: Props): Promise<Metadata> => privateMetadata((await find(props)).member!.name);

  async function Page(props: Props) {
    const { member: found, mine } = await find(props);
    const member = found!;
    const links = [
      member.website && { href: member.website, label: member.website.replace(/^https?:\/\/(www\.)?|\/$/g, "") },
      member.telegram && { href: `https://t.me/${member.telegram}`, label: `Telegram: ${member.telegram}` },
      member.github && { href: `https://github.com/${member.github}`, label: `GitHub: ${member.github}` },
    ].filter((link) => link !== "");
    const alternate = `${ACCOUNT[otherLang(lang)].member}/${encodeURIComponent(member.username)}`;

    return (
      <Frame lang={lang} alternate={alternate} className="member">
        {mine && !member.public && <p className="notice-bar">{t.onlyYou}</p>}
        <header>
          <Avatar name={member.name} src={member.avatar} alt={t.avatarOf(member.name)} />
          <div>
            <h1>{member.name}</h1>
            <p className="meta">
              <span>@{member.username}</span>
              {member.owner && <strong className="badge">{t.owner}</strong>}
              <span>{t.joined(formatDate(member.joined, lang))}</span>
            </p>
          </div>
        </header>
        {(member.work || member.city) && <p className="member-work">{[member.work, member.city].filter(Boolean).join(", ")}</p>}
        {member.about && <p className="member-about">{member.about}</p>}
        {links.length > 0 && (
          <ul className="member-links">
            {links.map(({ href, label }) => (
              <li key={href}>
                <a href={href} rel="nofollow ugc noopener">
                  {label}
                </a>
              </li>
            ))}
          </ul>
        )}
        {mine && (
          <Link className="cta" href={ACCOUNT[lang].settings}>
            {t.edit}
          </Link>
        )}
      </Frame>
    );
  }

  return { generateMetadata, Page };
}
