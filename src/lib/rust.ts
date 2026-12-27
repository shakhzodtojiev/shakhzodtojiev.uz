/**
 * Runs exercises on the Rust Playground, the Rust project's own public service. The visitor's browser talks to it
 * directly, so no visitor's code ever runs on this server. The Rust book's "Run" buttons use the same address.
 */
export const PLAYGROUND = "https://play.rust-lang.org";

export type Check = [call: string, answer: string];
export type Checked = { call: string; answer: string; got?: string; right: boolean };
/** `failed` means the code didn't compile or stopped with an error, and `text` then says why. */
export type Run = { status: "ok" | "failed"; text: string } | { status: "slow" | "down" };

const MARK = "\u0001";
const raw = (text: string) => `r####"${text}"####`;

/** Wraps the visitor's code so that every check prints its answer. The code keeps its line numbers for error messages. */
export function withChecks(code: string, checks: Check[]) {
  const lines = checks.map(([call, answer]) => `show(${raw(call)}, format!("{:?}", ${call}), format!("{:?}", ${answer}));`);
  return `#[allow(dead_code)] mod lab { ${code}
pub fn run_checks() {
fn show(call: &str, got: String, answer: String) { println!("\\n\\u{1}{call}\\u{1}{got}\\u{1}{answer}\\u{1}"); }
${lines.join("\n")}
} }
fn main() { lab::run_checks() }
`;
}

/** Splits what a checked program printed into answers and everything else. */
export function readChecks(printed: string, checks: Check[]) {
  const answers = new Map<string, { got: string; answer: string }>();
  const rest = printed.replace(/\n?\u0001([^\u0001]*)\u0001([^\u0001]*)\u0001([^\u0001]*)\u0001\n?/g, (_, call, got, answer) => {
    answers.set(call, { got, answer });
    return "";
  });
  // Checks after the one that stopped the program have no answer.
  const rows = checks.map(([call, answer]): Checked => {
    const found = answers.get(call);
    return { call, answer: found?.answer ?? answer, got: found?.got, right: found !== undefined && found.got === found.answer };
  });
  return { rows, rest: rest.trim() };
}

/** Tells the compiler's errors from those of a program that did start. */
export const notCompiled = (text: string) => /^error(\[E\d+\])?:/m.test(text);

/** Leaves out Cargo's own lines, which say nothing about the visitor's code. */
export function tidy(text: string) {
  return text
    .split("\n")
    .filter((line) => !/^\s*(Compiling playground|Finished `|Running `)|^note: run with `RUST_BACKTRACE|^error: (could not compile|aborting due)|^For more information about this error/.test(line))
    .join("\n")
    .trim();
}

export async function runRust(code: string): Promise<Run> {
  try {
    const response = await fetch(`${PLAYGROUND}/evaluate.json`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ version: "stable", optimize: "0", edition: "2024", code }),
      credentials: "omit",
      referrerPolicy: "no-referrer",
      signal: AbortSignal.timeout(30_000),
    });
    const { result = "", error } = (await response.json()) as { result?: string; error?: string | null };
    if (!response.ok) return { status: /time/i.test(error ?? "") ? "slow" : "down" };
    // Markers are read before tidying, so they stay untouched here.
    if (!error) return { status: "ok", text: result };
    // A program that runs too long is killed without a word about why.
    return /\berror\b|panicked|overflowed/.test(error) ? { status: "failed", text: error } : { status: "slow" };
  } catch (problem) {
    return { status: problem instanceof DOMException && problem.name === "TimeoutError" ? "slow" : "down" };
  }
}

/** Trailing spaces and empty lines at the end don't count. */
export const samePrinted = (a: string, b: string) => clean(a) === clean(b);
const clean = (text: string) => text.split("\n").map((line) => line.trimEnd()).join("\n").trim();
