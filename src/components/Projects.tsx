import type { Project } from "@/lib/api";
import { copy, type Lang } from "@/lib/copy";

export function Projects({ projects, lang }: { projects: Project[]; lang: Lang }) {
  const t = copy[lang];
  return (
    <ul className="projects">
      {projects.map((project) => (
        <li key={project.id}>
          <div>
            <h3>{project.name}</h3>
            <p className="status" data-status={project.status}>
              {t.status[project.status]}
            </p>
          </div>
          <div className="project-body">
            <div>
              <p className="project-lead">{project.summary}</p>
              <p>{project.description}</p>
              {project.stack.length > 0 && <p className="meta">{project.stack.join(", ")}</p>}
              {(project.live_url || project.repo_url) && (
                <p className="project-links">
                  {project.live_url && <a href={project.live_url}>{t.site}</a>}
                  {project.repo_url && <a href={project.repo_url}>{t.code}</a>}
                </p>
              )}
            </div>
            {project.cover && (
              <img src={project.cover.url} width={project.cover.width} height={project.cover.height} alt="" loading="lazy" />
            )}
          </div>
        </li>
      ))}
    </ul>
  );
}
