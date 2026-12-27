import type { Lab } from "@/lib/api";
import type { Lang } from "@/lib/copy";
import { labCopy } from "@/lib/labCopy";
import { PLAYGROUND } from "@/lib/rust";
import { LabEditor } from "./LabEditor";
import { Markdown } from "./Markdown";

/** The exercises under a lesson. */
export function Labs({ labs, lang }: { labs: Lab[]; lang: Lang }) {
  const t = labCopy[lang];
  const [before, after] = t.where;
  return (
    <section className="labs" aria-labelledby="lab">
      <h2 id="lab">{t.title}</h2>
      <p>{t.lead}</p>
      <noscript>
        <p className="notice-bar">{t.noScript}</p>
      </noscript>
      <ol>
        {labs.map(({ title, text, hint, lang: textLang, ...lab }, i) => (
          <li key={lab.id} id={`lab-${i + 1}`}>
            <LabEditor
              {...lab}
              lang={lang}
              textLang={textLang === lang ? undefined : textLang}
              number={t.number(i + 1, labs.length)}
              title={title}
              text={<Markdown text={text} />}
              hint={hint && <Markdown text={hint} />}
              answer={<Markdown text={`\`\`\`rust\n${lab.solution}\n\`\`\``} />}
            />
          </li>
        ))}
      </ol>
      <p className="hint">
        {before}
        <a href={PLAYGROUND}>Rust Playground</a>
        {after}
      </p>
    </section>
  );
}
