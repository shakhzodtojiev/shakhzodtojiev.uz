import Link from "next/link";
import type { QuizItem } from "@/lib/api";
import { PATHS, type Lang } from "@/lib/copy";
import { quizCopy } from "@/lib/quizCopy";

export const quizPath = ({ slug }: { slug: string }, lang: Lang) => `${PATHS[lang].quiz}/${slug}`;

export function QuizList({ quizzes, lang }: { quizzes: QuizItem[]; lang: Lang }) {
  return (
    <ol className="posts">
      {quizzes.map((quiz) => (
        <li key={quiz.slug} lang={quiz.lang === lang ? undefined : quiz.lang}>
          <h3>
            <Link href={quizPath(quiz, lang)}>{quiz.title}</Link>
          </h3>
          {quiz.summary && <p>{quiz.summary}</p>}
          <p className="meta" lang={lang}>
            {quizCopy[lang].count(quiz.questions)}
          </p>
        </li>
      ))}
    </ol>
  );
}
