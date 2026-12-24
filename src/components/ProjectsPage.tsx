import { connection } from "next/server";
import { getSite } from "@/lib/api";
import { copy, type Lang } from "@/lib/copy";
import { Footer } from "./Footer";
import { Header } from "./Header";
import { Projects } from "./Projects";

export async function ProjectsPage({ lang }: { lang: Lang }) {
  await connection();
  const { projects } = await getSite(lang);
  const t = copy[lang];
  return (
    <>
      <Header lang={lang} section="projects" />
      <main className="listing" id="main">
        <h1>{t.sections.projects}</h1>
        {projects.length > 0 ? <Projects projects={projects} lang={lang} /> : <p className="empty">{t.empty.projects}</p>}
      </main>
      <div className="band">
        <Footer lang={lang} />
      </div>
    </>
  );
}
