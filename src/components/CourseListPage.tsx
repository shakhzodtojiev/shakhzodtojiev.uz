import { connection } from "next/server";
import { getCourses } from "@/lib/api";
import { copy, type Lang } from "@/lib/copy";
import { courseCopy } from "@/lib/courseCopy";
import { CourseList } from "./CourseList";
import { Footer } from "./Footer";
import { Header } from "./Header";

export async function CourseListPage({ lang }: { lang: Lang }) {
  await connection();
  const { items } = await getCourses(lang);
  const t = copy[lang];

  return (
    <>
      <Header lang={lang} section="course" />
      <main className="listing" id="main">
        <h1>{t.sections.course}</h1>
        <p className="listing-lead">{courseCopy[lang].lead}</p>
        {items.length > 0 ? <CourseList courses={items} lang={lang} /> : <p className="empty">{t.empty.course}</p>}
      </main>
      <div className="band">
        <Footer lang={lang} />
      </div>
    </>
  );
}
