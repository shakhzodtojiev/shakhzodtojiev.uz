/**
 * Checks the Rust in content/lessons with the compiler on this computer:
 *   node --experimental-strip-types ops/check-lessons.mts
 * Every solution has to pass its exercise, and the code a reader starts from must not. Code blocks in the text that
 * have fn main have to compile, except the ones marked ```rust error, which must not.
 */
import { execFile } from "node:child_process";
import { mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync, existsSync } from "node:fs";
import { availableParallelism, tmpdir } from "node:os";
import { join } from "node:path";
import { promisify } from "node:util";
import { readChecks, samePrinted, withChecks, type Check } from "../src/lib/rust.ts";

const run = promisify(execFile);
const root = join(import.meta.dirname, "../content/lessons");
const temporary = mkdtempSync(join(tmpdir(), "lessons-"));
const jobs: (() => Promise<string | undefined>)[] = [];
let count = 0;

/** What the program prints, or undefined when it doesn't compile or fails. */
async function result(code: string, start = true) {
  const file = join(temporary, `p${count++}`);
  writeFileSync(`${file}.rs`, code);
  try {
    await run("rustc", ["--edition", "2024", "-A", "warnings", "-o", file, `${file}.rs`]);
    return start ? (await run(file, { timeout: 10_000 })).stdout : "";
  } catch (problem) {
    lastProblem = (problem as { stderr?: string }).stderr ?? String(problem);
  }
}
let lastProblem = "";

for (const slug of readdirSync(root)) {
  const read = (name: string) => readFileSync(join(root, slug, name), "utf8").trim();
  const { labs = [] } = JSON.parse(read("lesson.json")) as { labs?: { file: string; checks?: string[]; output?: string }[] };

  for (const { file, checks: lines = [], output = "" } of labs) {
    const checks = lines.map((line) => line.split(" => ") as Check);
    const passes = async (code: string) => {
      const printed = await result(checks.length ? withChecks(code, checks) : code);
      if (printed === undefined) return false;
      return checks.length ? readChecks(printed, checks).rows.every(({ right }) => right) : samePrinted(printed, output);
    };
    jobs.push(async () => ((await passes(read(`${file}.solution.rs`))) ? undefined : `${slug}: the solution of ${file} fails\n${lastProblem}`));
    jobs.push(async () => ((await passes(read(`${file}.rs`))) ? `${slug}: ${file} is already solved at the start` : undefined));
  }

  for (const name of ["uz.md", "en.md"].filter((name) => existsSync(join(root, slug, name)))) {
    for (const [, mark, code] of read(name).matchAll(/^```rust( error)?\n(.*?)^```/gms)) {
      if (!/fn main/.test(code)) continue;
      const line = code.trim().split("\n").find((text) => /\w/.test(text));
      jobs.push(async () => {
        const works = (await result(code, false)) !== undefined;
        return works === !mark ? undefined : `${slug}/${name}: a block ${mark ? "marked error compiles" : "doesn't compile"}: ${line}\n${mark ? "" : lastProblem}`;
      });
    }
  }
}

const total = jobs.length;
const problems: string[] = [];
await Promise.all(
  Array.from({ length: availableParallelism() }, async () => {
    for (let job = jobs.shift(); job; job = jobs.shift()) {
      const problem = await job();
      if (problem) problems.push(problem);
    }
  }),
);
rmSync(temporary, { recursive: true });
console.log(problems.join("\n") || `${total} pieces of Rust are fine`);
process.exitCode = problems.length ? 1 : 0;
