import Link from "next/link";
import type { CourseItem } from "@/lib/api";
import { PATHS, type Lang } from "@/lib/copy";
import { courseCopy } from "@/lib/courseCopy";

export const coursePath = ({ slug }: { slug: string }, lang: Lang) => `${PATHS[lang].course}/${slug}`;

export function CourseList({ courses, lang }: { courses: CourseItem[]; lang: Lang }) {
  return (
    <ol className="posts">
      {courses.map((course) => (
        <li key={course.slug} lang={course.lang === lang ? undefined : course.lang}>
          <h3>
            <Link href={coursePath(course, lang)}>{course.title}</Link>
          </h3>
          {course.summary && <p>{course.summary}</p>}
          <p className="meta" lang={lang}>
            {courseCopy[lang].count(course.lessons)}
          </p>
        </li>
      ))}
    </ol>
  );
}
