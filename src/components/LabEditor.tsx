"use client";

import { useEffect, useId, useRef, useState, type KeyboardEvent, type ReactNode } from "react";
import type { Lab } from "@/lib/api";
import type { Lang } from "@/lib/copy";
import { labCopy } from "@/lib/labCopy";
import { notCompiled, readChecks, runRust, samePrinted, tidy, withChecks, type Checked } from "@/lib/rust";

type Props = Pick<Lab, "id" | "code" | "checks" | "output"> & {
  lang: Lang;
  textLang?: Lang;
  number: string;
  title: string;
  text: ReactNode;
  hint: ReactNode;
  answer: ReactNode;
};

type Result = { tone: "right" | "wrong" | "plain"; note: string; rows?: Checked[]; text?: string; expected?: string };

/** The code and whether it is solved stay in this browser only. */
function load(key: string): { code?: string; solved?: boolean } {
  try {
    return JSON.parse(localStorage.getItem(key) ?? "{}");
  } catch {
    return {};
  }
}

function store(key: string, value: { code: string; solved: boolean }) {
  try {
    localStorage.setItem(key, JSON.stringify(value));
  } catch {
    // Private windows may refuse. The exercise still works.
  }
}

export function LabEditor({ id, code: start, checks, output, lang, textLang, number, title, text, hint, answer }: Props) {
  const t = labCopy[lang];
  const key = `lab-${id}`;
  const field = useId();
  const [code, setCode] = useState(start);
  const [before, setBefore] = useState<string>();
  const [solved, setSolved] = useState(false);
  const [ready, setReady] = useState(false);
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState<Result>();
  const leaving = useRef(false);

  useEffect(() => {
    const saved = load(key);
    if (saved.code) setCode(saved.code);
    setSolved(Boolean(saved.solved));
    setReady(true);
  }, [key]);

  function change(next: string) {
    setCode(next);
    store(key, { code: next, solved });
  }

  function reset() {
    setBefore(code);
    change(start);
    setResult(undefined);
  }

  function undo() {
    change(before!);
    setBefore(undefined);
  }

  /** Tab and Enter work the way they do in a code editor. insertText keeps the browser's own undo working. */
  function onKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    const { key: pressed, currentTarget: area, shiftKey, ctrlKey, metaKey, altKey } = event;
    if (pressed === "Escape") {
      leaving.current = true;
      return;
    }
    const out = leaving.current;
    if (pressed !== "Shift") leaving.current = false;
    if (shiftKey || ctrlKey || metaKey || altKey || event.nativeEvent.isComposing) return;
    if (pressed === "Tab" && !out) {
      event.preventDefault();
      document.execCommand("insertText", false, "    ");
    } else if (pressed === "Enter") {
      const line = area.value.slice(0, area.selectionStart).split("\n").pop()!;
      const indent = line.match(/^ */)![0] + (/[{([]\s*$/.test(line) ? "    " : "");
      event.preventDefault();
      document.execCommand("insertText", false, "\n" + indent);
    }
  }

  function judge(rows: Checked[], text: string, failed: boolean): Result {
    const right = rows.filter((row) => row.right).length;
    // Nothing was answered: the code didn't compile, and an empty table would only be in the way.
    if (failed && rows.every(({ got }) => got === undefined)) return { tone: "wrong", note: t.failed, text };
    if (right === rows.length) return { tone: "right", note: t.right, rows, text };
    return { tone: "wrong", note: t.wrong(right, rows.length), rows, text };
  }

  async function evaluate(checking: boolean): Promise<Result> {
    const run = await runRust(checking && checks.length ? withChecks(code, checks) : code);
    if (!("text" in run)) return { tone: "wrong", note: t[run.status] };
    const failed = run.status === "failed";
    if (checking && checks.length) {
      if (failed && notCompiled(run.text)) {
        // Compiled again without the checks around it, so that the message shows only lines the visitor wrote.
        const own = await runRust(code);
        if (!("text" in own)) return { tone: "wrong", note: t[own.status] };
        if (own.status === "failed" && notCompiled(own.text)) return { tone: "wrong", note: t.failed, text: tidy(own.text) };
        // The code itself is fine, so the checks don't fit it: a function was renamed, or its types changed.
        return { tone: "wrong", note: t.mismatch, text: tidy(run.text).split("\n")[0] };
      }
      const { rows, rest } = readChecks(run.text, checks);
      return judge(rows, tidy(rest), failed);
    }
    if (failed) return { tone: "wrong", note: t.failed, text: tidy(run.text) };
    const text = run.text.trimEnd();
    if (!checking) return { tone: "plain", note: text ? t.finished : t.nothing, text };
    return samePrinted(text, output) ? { tone: "right", note: t.right, text } : { tone: "wrong", note: t.different, text, expected: output };
  }

  async function launch(checking: boolean) {
    setBusy(true);
    setResult(undefined);
    const next = await evaluate(checking);
    setResult(next);
    setBusy(false);
    if (next.tone === "right") {
      setSolved(true);
      store(key, { code, solved: true });
    }
  }

  return (
    <article className="lab">
      <p className="meta">
        <span>{number}</span>
        {solved && <span className="verdict" data-mark="right">{t.solved}</span>}
      </p>
      <div lang={textLang}>
        <h3>{title}</h3>
        {text}
      </div>
      <label className="hidden" htmlFor={field}>
        {t.editor}: {title}
      </label>
      <textarea
        id={field}
        className="code"
        value={code}
        rows={code.split("\n").length + 1}
        spellCheck={false}
        autoCapitalize="off"
        autoCorrect="off"
        autoComplete="off"
        wrap="off"
        aria-describedby={`${field}-keys`}
        onChange={(event) => change(event.target.value)}
        onKeyDown={onKeyDown}
      />
      <p className="hint" id={`${field}-keys`}>
        {t.keys}
      </p>
      <div className="lab-actions">
        <button type="button" className="cta" disabled={!ready || busy} onClick={() => launch(true)}>
          {busy ? t.working : t.check}
        </button>
        <button type="button" className="quiet" disabled={!ready || busy || !/fn\s+main\s*\(/.test(code)} onClick={() => launch(false)}>
          {t.run}
        </button>
        {before !== undefined && code === start ? (
          <button type="button" className="quiet" onClick={undo}>
            {t.undo}
          </button>
        ) : (
          code !== start && (
            <button type="button" className="quiet" disabled={busy} onClick={reset}>
              {t.reset}
            </button>
          )
        )}
      </div>
      <div className="lab-result" role="status" data-tone={result?.tone}>
        {result && (
          <>
            <p>
              <b>{result.note}</b>
            </p>
            {result.rows && (
              <div className="table">
                <table>
                  <thead>
                    <tr>
                      <th scope="col">{t.call}</th>
                      <th scope="col">{t.answer}</th>
                      <th scope="col">{t.got}</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.rows.map(({ call, answer, got, right }) => (
                      <tr key={call} data-mark={right ? "right" : "wrong"}>
                        <td><code>{call}</code></td>
                        <td data-label={t.answer}><code>{answer}</code></td>
                        <td data-label={t.got}>
                          <span aria-hidden="true">{right ? "✓ " : "✗ "}</span>
                          {got === undefined ? t.none : <code>{got}</code>}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
            {result.text && (
              <>
                {(result.rows || result.expected !== undefined) && <p>{t.printed}:</p>}
                <pre tabIndex={0}>{result.text}</pre>
              </>
            )}
            {result.expected !== undefined && (
              <>
                <p>{t.expected}:</p>
                <pre tabIndex={0}>{result.expected}</pre>
              </>
            )}
          </>
        )}
      </div>
      {hint && (
        <details>
          <summary>{t.hint}</summary>
          <div lang={textLang}>{hint}</div>
        </details>
      )}
      <details>
        <summary>{t.solution}</summary>
        {answer}
      </details>
    </article>
  );
}
