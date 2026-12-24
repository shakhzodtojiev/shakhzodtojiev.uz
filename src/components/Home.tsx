import Image from "next/image";
import { connection } from "next/server";
import { getSite } from "@/lib/api";
import { copy, PATHS, SITE_URL, type Lang } from "@/lib/copy";
import { ContactForm } from "./ContactForm";
import { Rack } from "./Rack";
import { getTheme } from "./Shell";
import { ThemeSwitch } from "./ThemeSwitch";

export async function Home({ lang }: { lang: Lang }) {
  // Build paytida Django ishlamaydi, sahifa birinchi so'rovda yig'iladi.
  await connection();
  const { profile, links, projects } = await getSite(lang);
  const t = copy[lang];
  const photo = (
    <Image src="/shakhzod.jpg" alt={t.photo} width={400} height={400} sizes="(max-width: 860px) 160px, 400px" />
  );
  const other: Lang = lang === "uz" ? "en" : "uz";

  const person = {
    "@context": "https://schema.org",
    "@type": "Person",
    name: profile.name,
    jobTitle: profile.title,
    url: SITE_URL,
    sameAs: links.map((link) => link.url),
  };

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(person).replace(/</g, "\\u003c") }}
      />
      <header className="top">
        <ThemeSwitch lang={lang} initial={await getTheme()} />
        <a href={PATHS[other]} hrefLang={other} lang={other}>
          {t.otherLang}
        </a>
      </header>
      <main id="main">
        <div className="intro">
          <div className="intro-text">
            <h1>{profile.name}</h1>
            <p className="title">{profile.title}</p>
            <p className="lead">{profile.intro}</p>
            <a className="cta" href="#write">
              {t.write}
            </a>
            <ul className="links">
              {links.map((link) => (
                <li key={link.url}>
                  <a href={link.url} rel="me">
                    {link.label}
                  </a>
                </li>
              ))}
            </ul>
          </div>
          {projects.length > 0 ? <Rack projects={projects} lang={lang} /> : <div className="intro-photo">{photo}</div>}
        </div>
        <section className={projects.length > 0 ? "contact" : "contact uncabled"} id="write" aria-labelledby="contact-title">
          <div className="contact-text">
            <h2 id="contact-title">{t.write}</h2>
            <p>{t.contactText}</p>
          </div>
          <div className="contact-form">
            {projects.length > 0 && <span className="cable" aria-hidden="true" />}
            <ContactForm lang={lang} />
          </div>
        </section>
        {profile.about && (
          <section className="about" aria-labelledby="about-title">
            {projects.length > 0 && photo}
            <div>
              <h2 id="about-title">{t.about}</h2>
              <p>{profile.about}</p>
            </div>
          </section>
        )}
      </main>
    </>
  );
}
