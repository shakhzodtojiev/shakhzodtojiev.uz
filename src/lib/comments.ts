import "server-only";
import { call, getMe } from "./account";

export type Comment = {
  id: number;
  /** A deleted or hidden comment has neither author nor text. `name` is null for someone who hasn't set one yet. */
  author: { name: string | null; avatar: string | null; username: string | null; owner: boolean } | null;
  text: string | null;
  created_at: string;
  edited: boolean;
  mine: boolean;
  can_hide: boolean;
};

export type Thread = Comment & { replies: Comment[] };
type Comments = { open: boolean; count: number; threads: Thread[]; page: number; pages: number };

/** Which page to open: its number, or the one holding this comment */
export type Place = { page?: string; comment?: string };

/** The article opens even if the comments fail to load. */
export async function getComments(slug: string, { page, comment }: Place) {
  try {
    const me = await getMe();
    // With an expired key, Django wouldn't return the comments either.
    const query = new URLSearchParams({ page: String(page ?? 1), with: String(comment ?? "") });
    const { data } = await call<Comments>(`/posts/${encodeURIComponent(slug)}/comments/?${query}`, me ? {} : { key: null });
    return { me, data };
  } catch (error) {
    console.error(error);
    return { me: null, data: undefined };
  }
}
