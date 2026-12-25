import Link from "next/link";
import { accountCopy } from "@/lib/accountCopy";
import { commentCopy } from "@/lib/commentCopy";
import { getComments, type Comment, type Place } from "@/lib/comments";
import { ACCOUNT, COMMENTS, COMMENTS_TITLE, copy, formatTime, withNext, type Lang } from "@/lib/copy";
import { Avatar } from "../account/Avatar";
import { CommentForm } from "./CommentForm";
import { CommentText } from "./CommentText";
import { CommentTools } from "./CommentTools";
import { Said } from "./Said";

type Props = { lang: Lang; slug: string; path: string; place: Place };

/** Comments under an article or a community topic: the form first, then the comments, newest first. */
export async function Comments({ lang, slug, path, place }: Props) {
  const t = commentCopy[lang];
  const { me, data } = await getComments(slug, place);
  const threads = data?.threads ?? [];
  const canWrite = Boolean(me && data?.open);
  const pageLink = (page: number) => `${path}${page > 1 ? `?comments=${page}` : ""}${COMMENTS}`;

  function comment(item: Comment, canReply: boolean) {
    if (!item.author || item.text === null) return <p className="comment-gone">{t.gone}</p>;
    const name = item.author.name ?? t.noName;
    return (
      <article className="comment">
        <Avatar name={name} src={item.author.avatar} />
        <div>
          <p className="meta">
            {item.author.username ? (
              <Link className="comment-name" href={`${ACCOUNT[lang].member}/${encodeURIComponent(item.author.username)}`}>
                {name}
              </Link>
            ) : (
              <span className="comment-name">{name}</span>
            )}
            {item.author.owner && <strong className="badge">{t.owner}</strong>}
            <time dateTime={item.created_at}>{formatTime(item.created_at, lang)}</time>
            {item.edited && <span>{t.edited}</span>}
          </p>
          <CommentText text={item.text} />
          {(canReply || item.mine || item.can_hide) && (
            <CommentTools
              lang={lang}
              slug={slug}
              id={item.id}
              name={name}
              text={item.mine ? item.text : undefined}
              canReply={canReply}
              canHide={item.can_hide}
            />
          )}
        </div>
      </article>
    );
  }

  return (
    <section className="comments" id={COMMENTS.slice(1)} aria-labelledby={COMMENTS_TITLE}>
      <Said>
        <h2 id={COMMENTS_TITLE} tabIndex={-1}>
          {t.title} {data && data.count > 0 && <span className="count">{data.count}</span>}
        </h2>
        {!data ? (
          <p>{t.down}</p>
        ) : !data.open ? (
          <p>{t.closed}</p>
        ) : me ? (
          <CommentForm lang={lang} slug={slug}>
            <p className="hint">
              {t.as(me.shown_name ?? t.noName)} <Link href={ACCOUNT[lang].settings}>{t.changeName}</Link>
            </p>
          </CommentForm>
        ) : (
          <>
            <p>{t.signIn}</p>
            <div className="actions">
              <Link className="cta" href={withNext(ACCOUNT[lang].login, path)}>
                {accountCopy[lang].login}
              </Link>
              <Link className="quiet" href={withNext(ACCOUNT[lang].signup, path)}>
                {accountCopy[lang].signup}
              </Link>
            </div>
          </>
        )}
        {data && !threads.length && <p className="comments-empty">{data.open ? t.empty : t.emptyClosed}</p>}
        {threads.length > 0 && (
          <ol className="threads">
            {threads.map((thread) => (
              <li key={thread.id} id={`comment-${thread.id}`} tabIndex={-1}>
                {comment(thread, canWrite && Boolean(thread.author))}
                {thread.replies.length > 0 && (
                  <ol className="replies" aria-label={thread.author ? t.replies(thread.author.name ?? t.noName) : t.repliesGone}>
                    {thread.replies.map((reply) => (
                      <li key={reply.id} id={`comment-${reply.id}`} tabIndex={-1}>
                        {comment(reply, false)}
                      </li>
                    ))}
                  </ol>
                )}
              </li>
            ))}
          </ol>
        )}
        {data && data.pages > 1 && (
          <nav className="pages" aria-label={t.title}>
            {data.page > 1 && <Link href={pageLink(data.page - 1)}>{copy[lang].newer}</Link>}
            <span>{copy[lang].page(data.page, data.pages)}</span>
            {data.page < data.pages && <Link href={pageLink(data.page + 1)}>{copy[lang].older}</Link>}
          </nav>
        )}
      </Said>
    </section>
  );
}
