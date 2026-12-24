import "server-only";
import { call, getMe } from "./account";

export type Comment = {
  id: number;
  /** O'chirilgan yoki yashirilgan izohda muallif ham, matn ham yo'q. Hali ism qo'ymagan odamda name null. */
  author: { name: string | null; avatar: string | null; username: string | null; owner: boolean } | null;
  text: string | null;
  created_at: string;
  edited: boolean;
  mine: boolean;
  can_hide: boolean;
};

export type Thread = Comment & { replies: Comment[] };
type Comments = { open: boolean; count: number; threads: Thread[]; page: number; pages: number };

/** Qaysi sahifa ochilsin: raqami yoki shu izoh turgani */
export type Place = { page?: string; izoh?: string };

/** Izohlar yuklanmasa ham maqola ochiladi. */
export async function getComments(slug: string, { page, izoh }: Place) {
  try {
    const me = await getMe();
    // Eskirgan kalit bilan so'rasak, Django izohlarni ham bermaydi.
    const query = new URLSearchParams({ page: String(page ?? 1), with: String(izoh ?? "") });
    const { data } = await call<Comments>(`/posts/${encodeURIComponent(slug)}/comments/?${query}`, me ? {} : { key: null });
    return { me, data };
  } catch (error) {
    console.error(error);
    return { me: null, data: undefined };
  }
}
