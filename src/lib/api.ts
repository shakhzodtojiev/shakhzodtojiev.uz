import type { Kind, Lang } from "./copy";

const API_URL = process.env.DJANGO_API_URL ?? "http://localhost:8000/api/v1";

export type Picture = { url: string; width: number; height: number };
export type Topic = { slug: string; name: string };

export type Project = {
  id: number;
  name: string;
  summary: string;
  description: string;
  stack: string[];
  status: "live" | "open" | "building";
  cover: Picture | null;
  repo_url: string;
  live_url: string;
};

export type Post = {
  slug: string;
  kind: Kind;
  title: string;
  summary: string;
  cover: Picture | null;
  topics: Topic[];
  minutes: number;
  lang: Lang;
  published_at: string;
  /** Only in lists of community topics */
  comments?: number;
  active_at?: string;
};

export type QuizItem = {
  slug: string;
  title: string;
  summary: string;
  topics: Topic[];
  /** How many questions there are */
  questions: number;
  lang: Lang;
  published_at: string;
};

export type CourseItem = {
  slug: string;
  title: string;
  summary: string;
  topics: Topic[];
  /** How many lessons are out */
  lessons: number;
  lang: Lang;
  published_at: string;
};

export type EntryLink = { slug: string; title: string; lang: Lang };

export type Course = Omit<CourseItem, "lessons"> & {
  draft: boolean;
  quiz: EntryLink | null;
  lessons: (EntryLink & { summary: string; minutes: number; draft: boolean; quiz: EntryLink | null; labs: number })[];
};

export type ProgramItem = {
  slug: string;
  title: string;
  summary: string;
  /** Paid or closed programs it can take the place of */
  replaces: string;
  license: string;
  topics: Topic[];
  lang: Lang;
  published_at: string;
};

export type Program = ProgramItem & {
  body: string;
  install: string;
  cover: Picture | null;
  site_url: string;
  repo_url: string;
  tested_version: string;
  tested_at: string | null;
  quiz: EntryLink | null;
  video_url: string;
  /** A reader who wrote the page, or null when the owner did */
  author: { name: string; github: string } | null;
  updated_at: string;
  draft: boolean;
};
export type ProgramPage = { items: ProgramItem[]; topics: Topic[]; page: number; pages: number };

export type TaskKind = "translation" | "text" | "code" | "test";

/** An open task in someone else's open source project */
export type Task = {
  id: number;
  kind: TaskKind;
  project: string;
  title: string;
  text: string;
  url: string;
  /** Can be done in the browser, with nothing to install */
  easy: boolean;
  lang: Lang;
};
/** `guide` is the address of the article about the first contribution, when it is out. */
export type TaskPage = { items: Task[]; kinds: TaskKind[]; guide: string | null };

/** Where an article or a quiz stands in its course */
export type LessonPlace = {
  course: EntryLink;
  number: number;
  total: number;
  article: EntryLink;
  previous: EntryLink | null;
  next: EntryLink | null;
  quiz: EntryLink | null;
  final: EntryLink | null;
};

/** The right answers aren't here: they come only after the quiz is handed in. */
export type Quiz = Omit<QuizItem, "questions"> & {
  draft: boolean;
  lesson: LessonPlace | null;
  /** The open source program this quiz is about */
  program: EntryLink | null;
  questions: { id: number; text: string; options: string[] }[];
};
export type QuizPage = { items: QuizItem[]; topics: Topic[]; page: number; pages: number };
export type QuizResult = {
  score: number;
  total: number;
  /** Only for a signed-in member: whether this was their first try */
  saved: "first" | "again" | null;
  questions: { id: number; correct: number; explanation: string }[];
};

/** A Rust exercise under an article */
export type Lab = {
  id: number;
  title: string;
  /** What to do, in Markdown */
  text: string;
  code: string;
  /** An expression and its right answer: ["double(4)", "8"]. Empty when the printed text is compared instead. */
  checks: [string, string][];
  output: string;
  hint: string;
  solution: string;
  lang: Lang;
};

export type FullPost = Post & { body: string; updated_at: string; draft: boolean; lesson: LessonPlace | null; labs: Lab[] };
export type PostPage = { items: Post[]; topics: Topic[]; page: number; pages: number };

export type Site = {
  profile: { name: string; headline: string; title: string; intro: string; about: string; photo: Picture | null };
  links: { label: string; url: string }[];
  /** All topics */
  fields: Topic[];
  /** Topics with something published under them */
  topics: Topic[];
  articles: Post[];
  news: Post[];
  discussions: Post[];
  courses: CourseItem[];
  quizzes: QuizItem[];
  programs: ProgramItem[];
  tasks: Task[];
  projects: Project[];
};

function url(path: string, params: Record<string, string | undefined>) {
  const query = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) if (value) query.set(key, value);
  return `${API_URL}${path}?${query}`;
}

/** A change in the admin panel shows on the site within a minute. */
async function read<T>(address: string): Promise<T> {
  const response = await fetch(address, { next: { revalidate: 60 } });
  if (!response.ok) throw new Error(`Django returned ${response.status}`);
  return response.json();
}

export const getSite = (lang: Lang, topic?: string) => read<Site>(url("/site/", { lang, topic }));

export const getPosts = (kind: Kind, lang: Lang, topic?: string, page?: string) =>
  read<PostPage>(url("/posts/", { kind, lang, topic, page }));

export const getQuizzes = (lang: Lang, topic?: string, page?: string) =>
  read<QuizPage>(url("/quizzes/", { lang, topic, page }));

export const getPrograms = (lang: Lang, topic?: string, page?: string) =>
  read<ProgramPage>(url("/programs/", { lang, topic, page }));

export const getTasks = (lang: Lang, kind?: string) => read<TaskPage>(url("/tasks/", { lang, kind }));

export const getCourses = (lang: Lang) => read<{ items: CourseItem[] }>(url("/courses/", { lang }));

/** One article, quiz, course or program. A draft is never cached, so the owner sees every change at once. */
async function one<T>(address: string, preview?: string): Promise<T | null> {
  const response = await fetch(address, preview ? { cache: "no-store" } : { next: { revalidate: 60 } });
  if (response.status === 404) return null;
  if (!response.ok) throw new Error(`Django returned ${response.status}`);
  return response.json();
}

export const getPost = (slug: string, lang: Lang, preview?: string) =>
  one<FullPost>(url(`/posts/${encodeURIComponent(slug)}/`, { lang, preview }), preview);

export const getQuiz = (slug: string, lang: Lang, preview?: string) =>
  one<Quiz>(url(`/quizzes/${encodeURIComponent(slug)}/`, { lang, preview }), preview);

export const getCourse = (slug: string, lang: Lang, preview?: string) =>
  one<Course>(url(`/courses/${encodeURIComponent(slug)}/`, { lang, preview }), preview);

export const getProgram = (slug: string, lang: Lang, preview?: string) =>
  one<Program>(url(`/programs/${encodeURIComponent(slug)}/`, { lang, preview }), preview);

/** The result, or the numbers of the questions left unanswered. */
export async function checkQuiz(
  quiz: { slug: string; lang: Lang; preview?: string },
  answers: Record<string, number>,
  ip: string,
  key?: string,
): Promise<{ status: number; result?: QuizResult; missing: string[] }> {
  const { slug, lang, preview } = quiz;
  const response = await fetch(url(`/quizzes/${encodeURIComponent(slug)}/check/`, { lang, preview }), {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Forwarded-For": ip, ...(key && { Authorization: `Bearer ${key}` }) },
    body: JSON.stringify({ answers }),
    cache: "no-store",
  });
  const { status } = response;
  // With an expired key the quiz is still checked, just not saved.
  if (status === 401 && key) return checkQuiz(quiz, answers, ip);
  if (status === 200) return { status, result: await response.json(), missing: [] };
  if (status === 400) return { status, missing: Object.keys((await response.json()).errors ?? {}) };
  return { status, missing: [] };
}

export type NewMessage = { name: string; contact: string; text: string };

export async function sendMessage(message: NewMessage, ip: string): Promise<number> {
  const response = await fetch(`${API_URL}/messages/`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Forwarded-For": ip },
    body: JSON.stringify(message),
    cache: "no-store",
  });
  return response.status;
}
