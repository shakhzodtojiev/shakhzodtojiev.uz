import type { Project } from "@/lib/api";
import { copy, type Lang } from "@/lib/copy";

const FREE_UNITS = 2;

/** Shkaf chetidagi raqamlar. Haqiqiy shkafdagidek pastdan yuqoriga sanaladi. */
function Rail({ top, units }: { top: number; units: number }) {
  return (
    <div className="rail" aria-hidden="true">
      {Array.from({ length: units }, (_, i) => (
        <span key={i}>{top - i}</span>
      ))}
    </div>
  );
}

function ProjectUnit({ project, top, open, lang }: { project: Project; top: number; open: boolean; lang: Lang }) {
  const t = copy[lang];
  return (
    <li className="slot">
      <Rail top={top} units={project.units} />
      <details className="unit" data-units={project.units} name="rack" open={open}>
        <summary className="plate">
          <span className="plate-text">
            <h3>{project.name}</h3>
            {project.units > 1 && <span className="summary">{project.summary}</span>}
          </span>
          {project.units > 2 && <span className="vent" aria-hidden="true" />}
          <span className="status" data-status={project.status}>
            {t.status[project.status]}
          </span>
          <svg className="chevron" viewBox="0 0 16 16" aria-hidden="true">
            <path d="m3 6 5 5 5-5" />
          </svg>
        </summary>
        <div className="drawer">
          {project.units === 1 && <p className="drawer-lead">{project.summary}</p>}
          <p>{project.description}</p>
          {project.stack.length > 0 && <p className="stack">{project.stack.join(", ")}</p>}
          <p className="drawer-links">
            {project.live_url && <a href={project.live_url}>{t.site}</a>}
            {project.repo_url && <a href={project.repo_url}>{t.code}</a>}
          </p>
        </div>
      </details>
    </li>
  );
}

export function Rack({ projects, lang }: { projects: Project[]; lang: Lang }) {
  const t = copy[lang];
  let top = projects.reduce((sum, project) => sum + project.units, FREE_UNITS);
  return (
    <section className="rack-area" aria-labelledby="projects">
      <h2 id="projects">{t.projects}</h2>
      <ol className="rack">
        {projects.map((project, i) => {
          const unitTop = top;
          top -= project.units;
          return <ProjectUnit key={project.id} project={project} top={unitTop} open={i === 0} lang={lang} />;
        })}
        <li className="slot">
          <Rail top={FREE_UNITS} units={FREE_UNITS} />
          <div className="free">
            <div>
              <h3>{t.freeSlot}</h3>
              <p>{t.freeSlotText}</p>
            </div>
            <span className="port" aria-hidden="true" />
          </div>
        </li>
      </ol>
    </section>
  );
}
