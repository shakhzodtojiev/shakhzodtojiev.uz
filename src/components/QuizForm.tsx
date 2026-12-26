"use client";

import { useActionState, useEffect, useRef, type ReactNode } from "react";
import Link from "next/link";
import { ACCOUNT, PATHS, withNext, type Lang } from "@/lib/copy";
import { submitQuiz, type QuizState } from "@/lib/quizActions";
import { quizCopy } from "@/lib/quizCopy";

type Question = { id: string; text: ReactNode; options: string[] };
type Props = { lang: Lang; textLang: Lang; slug: string; member: boolean; preview?: string; path: string; questions: Question[] };

const initial: QuizState = { answers: {}, missing: [] };

/** Works without JavaScript too: the page then comes back with the result in it. */
export function QuizForm({ lang, textLang, slug, member, preview, path, questions }: Props) {
  const t = quizCopy[lang];
  const [state, action, pending] = useActionState(submitQuiz, initial);
  const { answers, missing, result, problem } = state;
  const form = useRef<HTMLFormElement>(null);
  const score = useRef<HTMLHeadingElement>(null);
  const other = textLang === lang ? undefined : textLang;

  // Focus moves to the result, or to the first question left unanswered.
  useEffect(() => {
    if (result) score.current?.focus();
    else if (missing.length) form.current?.querySelector<HTMLElement>('[data-missing="true"] input')?.focus();
  }, [result, missing]);

  const signIn = !preview && <Link href={withNext(ACCOUNT[lang].login, path)}>{t.signIn}</Link>;

  function option(question: Question, text: string, place: number, correct?: number) {
    const picked = answers[question.id] === place;
    const mark = correct === undefined ? undefined : place === correct ? "right" : picked ? "wrong" : undefined;
    const note = [picked && t.yourAnswer, mark === "right" && t.rightAnswer].filter(Boolean).join(", ");
    return (
      <li key={place}>
        <label className="option" data-mark={mark}>
          <input type="radio" name={`q${question.id}`} value={place} defaultChecked={picked} disabled={Boolean(result)} />
          <span lang={other}>{text}</span>
          {mark && <span className="option-note">{note}</span>}
        </label>
      </li>
    );
  }

  return (
    <form className="form quiz" ref={form} action={action} noValidate>
      <input type="hidden" name="slug" value={slug} />
      <input type="hidden" name="lang" value={lang} />
      {preview && <input type="hidden" name="preview" value={preview} />}
      {result && (
        <div className="quiz-score">
          <h2 ref={score} tabIndex={-1}>
            {t.score(result.score, result.total)}
          </h2>
          {/* A plain link: a full reload starts the quiz from the beginning. */}
          <a className="cta" href={path}>
            {t.again}
          </a>
          {!preview && (
            <p className="quiz-saved">
              {result.saved ? (
                <>
                  {t.saved[result.saved]} <Link href={PATHS[lang].ranking}>{t.seeRanking}</Link>
                </>
              ) : (
                <>
                  {t.notSaved} {signIn}
                </>
              )}
            </p>
          )}
        </div>
      )}
      <ol className="questions">
        {questions.map((question, i) => {
          const checked = result?.questions.find(({ id }) => String(id) === question.id);
          const skipped = missing.includes(question.id);
          const right = checked && checked.correct === answers[question.id];
          return (
            <li key={question.id}>
              <input type="hidden" name="question" value={question.id} />
              <fieldset
                data-missing={skipped}
                aria-describedby={skipped ? `q${question.id}-error` : undefined}
                aria-labelledby={`q${question.id}-number q${question.id}-text`}
              >
                <p className="meta" id={`q${question.id}-number`}>
                  <span>{t.question(i + 1, questions.length)}</span>
                  {checked && (
                    <span className="verdict" data-mark={right ? "right" : "wrong"}>
                      {right ? t.right : t.wrong}
                    </span>
                  )}
                </p>
                <div id={`q${question.id}-text`} lang={other}>
                  {question.text}
                </div>
                <ul className="options">{question.options.map((text, place) => option(question, text, place, checked?.correct))}</ul>
                {skipped && (
                  <p className="error" id={`q${question.id}-error`}>
                    {t.missing}
                  </p>
                )}
                {checked?.explanation && (
                  <p className="explanation" lang={other}>
                    {checked.explanation}
                  </p>
                )}
              </fieldset>
            </li>
          );
        })}
      </ol>
      {!result && (
        <>
          <button type="submit" disabled={pending}>
            {pending ? t.sending : t.submit}
          </button>
          <p className="hint">{member ? t.privateMember : t.private} {!member && signIn}</p>
        </>
      )}
      <p className="form-result" role="status" data-result={problem}>
        {!pending && (problem ? t[problem] : missing.length > 0 && t.someMissing(missing.length))}
      </p>
    </form>
  );
}
