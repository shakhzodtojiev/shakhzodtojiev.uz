import Image from "next/image";
import Link from "next/link";
import { connection } from "next/server";
import { getSite, type Post } from "@/lib/api";
import { copy, PATHS, SITE_URL, type Kind, type Lang } from "@/lib/copy";
import { ContactForm } from "./ContactForm";
import { CourseList } from "./CourseList";
import { Footer } from "./Footer";
import { Header } from "./Header";
import { JsonLd } from "./JsonLd";
import { PostList } from "./PostList";
import { ProgramList } from "./ProgramList";
import { Projects } from "./Projects";
import { QuizList } from "./QuizList";
import { TaskList } from "./TaskList";
import { TopicFilter } from "./TopicFilter";

function Latest({ kind, posts, lang, topic }: { kind: Kind; posts: Post[]; lang: Lang; topic?: string }) {
  const t = copy[lang];
  // With a topic selected, empty sections aren't shown.
  if (posts.length === 0 && topic) return null;
  return (
    <section aria-labelledby={kind}>
      <h2 id={kind}>{t.sections[kind]}</h2>
      {posts.length > 0 ? <PostList posts={posts} lang={lang} lead={kind === "article"} /> : <p className="empty">{t.empty[kind]}</p>}
      {posts.length === 5 && (
        <Link className="all" href={topic ? `${PATHS[lang][kind]}?topic=${topic}` : PATHS[lang][kind]}>
          {t.all[kind]}
        </Link>
      )}
    </section>
  );
}

export async function Home({ lang, searchParams }: { lang: Lang; searchParams: Promise<{ topic?: string }> }) {
  // Django isn't running during the build, so the page is built on the first request.
  await connection();
  const asked = (await searchParams).topic;
  let site = await getSite(lang);
  const topic = site.topics.find(({ slug }) => slug === asked)?.slug;
  if (topic) site = await getSite(lang, topic);
  const { profile, links, fields, topics, articles, news, discussions, courses, quizzes, programs, tasks, projects } = site;
  const t = copy[lang];

  return (
    <>
      <JsonLd
        data={{
          "@type": "Person",
          name: profile.name,
          jobTitle: profile.title,
          url: SITE_URL,
          sameAs: links.map((link) => link.url),
        }}
      />
      <Header lang={lang} section="home" />
      <main id="main">
        <div className="hero">
          <div>
            <h1>{profile.headline || profile.name}</h1>
            <p className="hero-title">{profile.title}</p>
            <p className="hero-lead">{profile.intro}</p>
            <a className="cta" href="#write">
              {t.write}
            </a>
          </div>
          {profile.photo ? (
            <img src={profile.photo.url} width={profile.photo.width} height={profile.photo.height} alt={profile.name} />
          ) : (
            <Image src="/shakhzod.jpg" alt={t.photo} width={400} height={400} priority />
          )}
        </div>

        {topics.length > 0 ? (
          <TopicFilter lang={lang} path={PATHS[lang].home} topics={topics} current={topic} />
        ) : (
          <ul className="fields" aria-label={t.topics}>
            {fields.map(({ slug, name }) => (
              <li key={slug}>{name}</li>
            ))}
          </ul>
        )}

        <div className="latest">
          <Latest kind="article" posts={articles} lang={lang} topic={topic} />
          <Latest kind="news" posts={news} lang={lang} topic={topic} />
        </div>

        {courses.length > 0 && (
          <section className="block" aria-labelledby="course">
            <h2 id="course">{t.sections.course}</h2>
            <CourseList courses={courses} lang={lang} />
            {courses.length === 5 && (
              <Link className="all" href={PATHS[lang].course}>
                {t.all.course}
              </Link>
            )}
          </section>
        )}

        {programs.length > 0 && (
          <section className="block" aria-labelledby="program">
            <h2 id="program">{t.sections.program}</h2>
            <ProgramList programs={programs} lang={lang} />
            {programs.length === 5 && (
              <Link className="all" href={topic ? `${PATHS[lang].program}?topic=${topic}` : PATHS[lang].program}>
                {t.all.program}
              </Link>
            )}
          </section>
        )}

        {tasks.length > 0 && (
          <section className="block" aria-labelledby="contribute">
            <h2 id="contribute">{t.sections.contribute}</h2>
            <TaskList tasks={tasks} lang={lang} />
            <Link className="all" href={PATHS[lang].contribute}>
              {t.all.contribute}
            </Link>
          </section>
        )}

        {discussions.length > 0 && (
          <section className="block" aria-labelledby="discussion">
            <h2 id="discussion">{t.sections.discussion}</h2>
            <PostList posts={discussions} lang={lang} />
            {discussions.length === 5 && (
              <Link className="all" href={topic ? `${PATHS[lang].discussion}?topic=${topic}` : PATHS[lang].discussion}>
                {t.all.discussion}
              </Link>
            )}
          </section>
        )}

        {quizzes.length > 0 && (
          <section className="block" aria-labelledby="quiz">
            <h2 id="quiz">{t.sections.quiz}</h2>
            <QuizList quizzes={quizzes} lang={lang} />
            {quizzes.length === 5 && (
              <Link className="all" href={topic ? `${PATHS[lang].quiz}?topic=${topic}` : PATHS[lang].quiz}>
                {t.all.quiz}
              </Link>
            )}
          </section>
        )}

        {projects.length > 0 && (
          <section className="block" aria-labelledby="projects">
            <h2 id="projects">{t.sections.projects}</h2>
            <Projects projects={projects} lang={lang} />
          </section>
        )}

        {profile.about && (
          <section className="block about" id="about" aria-labelledby="about-title">
            <h2 id="about-title">{t.about}</h2>
            <p>{profile.about}</p>
          </section>
        )}
      </main>
      <div className="band">
        <section className="contact" id="write" aria-labelledby="contact-title">
          <div>
            <h2 id="contact-title">{t.write}</h2>
            <p>{t.contactText}</p>
          </div>
          <ContactForm lang={lang} />
        </section>
        <Footer lang={lang} />
      </div>
    </>
  );
}
