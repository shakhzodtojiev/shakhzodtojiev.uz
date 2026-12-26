import Link from "next/link";
import { connection } from "next/server";
import { getMe, getMyScores, getRanking } from "@/lib/account";
import { saveRanked } from "@/lib/accountActions";
import { ACCOUNT, copy, PATHS, withNext, type Lang } from "@/lib/copy";
import { rankingCopy } from "@/lib/rankingCopy";
import { AccountForm, Submit } from "./account/AccountForm";
import { Avatar } from "./account/Avatar";
import { Footer } from "./Footer";
import { Header } from "./Header";

/** What the visitor can do here: sign in, agree to take part, or see their own place. */
async function Yours({ lang }: { lang: Lang }) {
  const t = rankingCopy[lang];
  const me = await getMe();
  if (!me)
    return (
      <>
        <p>{t.guest}</p>
        <Link className="cta" href={withNext(ACCOUNT[lang].login, PATHS[lang].ranking)}>
          {t.signIn}
        </Link>
      </>
    );
  if (me.staff) return <p>{t.staff}</p>;
  if (!me.ranked)
    return (
      <>
        <p>{t.hidden}</p>
        <AccountForm lang={lang} action={saveRanked}>
          <input type="hidden" name="ranked" value="on" />
          <Submit>{t.join}</Submit>
        </AccountForm>
        <p className="hint">{t.joinHint}</p>
      </>
    );
  const scores = await getMyScores(lang);
  if (scores?.place) return <p className="ranking-place">{t.place(scores.place, scores.points)}</p>;
  return (
    <>
      <p>{t.noScores}</p>
      <Link className="cta" href={PATHS[lang].quiz}>
        {t.solve}
      </Link>
    </>
  );
}

export async function RankingPage({ lang }: { lang: Lang }) {
  await connection();
  const t = rankingCopy[lang];
  const { items, most } = await getRanking();

  return (
    <>
      <Header lang={lang} section="ranking" />
      <main className="listing" id="main">
        <h1>{copy[lang].sections.ranking}</h1>
        <p className="listing-lead">
          {t.lead} {most > 0 && t.most(most)}
        </p>
        <section className="ranking-you" aria-label={t.you}>
          <Yours lang={lang} />
        </section>
        {items.length > 0 ? (
          <ol className="ranking">
            {items.map(({ place, author, points, quizzes }, i) => {
              const name = author.name ?? t.noName;
              return (
                <li key={author.username ?? i}>
                  <span className="ranking-number">{place}</span>
                  <Avatar name={name} src={author.avatar} />
                  {author.username ? (
                    <Link className="ranking-name" href={`${ACCOUNT[lang].member}/${encodeURIComponent(author.username)}`}>
                      {name}
                    </Link>
                  ) : (
                    <span className="ranking-name">{name}</span>
                  )}
                  <span className="ranking-points">
                    <strong>{t.points(points)}</strong>
                    <span>{t.quizzes(quizzes)}</span>
                  </span>
                </li>
              );
            })}
          </ol>
        ) : (
          <p className="empty">{t.empty}</p>
        )}
      </main>
      <div className="band">
        <Footer lang={lang} />
      </div>
    </>
  );
}
