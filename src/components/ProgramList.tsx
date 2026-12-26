import Link from "next/link";
import type { ProgramItem } from "@/lib/api";
import { PATHS, type Lang } from "@/lib/copy";
import { programCopy } from "@/lib/programCopy";

export const programPath = ({ slug }: { slug: string }, lang: Lang) => `${PATHS[lang].program}/${slug}`;

export function ProgramList({ programs, lang }: { programs: ProgramItem[]; lang: Lang }) {
  const t = programCopy[lang];
  return (
    <ol className="posts">
      {programs.map((program) => (
        <li key={program.slug} lang={program.lang === lang ? undefined : program.lang}>
          <h3>
            <Link href={programPath(program, lang)}>{program.title}</Link>
          </h3>
          {program.summary && <p>{program.summary}</p>}
          {program.replaces && (
            <p className="meta" lang={lang}>
              <span>
                {t.replaces}: {program.replaces}
              </span>
            </p>
          )}
        </li>
      ))}
    </ol>
  );
}
