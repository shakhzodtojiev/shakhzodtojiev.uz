import type { Task } from "@/lib/api";
import { contributeCopy } from "@/lib/contributeCopy";
import type { Lang } from "@/lib/copy";

export function TaskList({ tasks, lang }: { tasks: Task[]; lang: Lang }) {
  const t = contributeCopy[lang];
  return (
    <ol className="posts">
      {tasks.map((task) => (
        <li key={task.id} lang={task.lang === lang ? undefined : task.lang}>
          <h3>
            {/* Other people's sites: the link opens there and passes no ranking on. */}
            <a href={task.url} rel="nofollow noopener">
              {task.title}
            </a>
          </h3>
          {task.text && <p>{task.text}</p>}
          <p className="meta" lang={lang}>
            <strong translate="no">{task.project}</strong>
            <span>{t.kinds[task.kind]}</span>
            {task.easy && <span className="badge">{t.easy}</span>}
          </p>
        </li>
      ))}
    </ol>
  );
}
