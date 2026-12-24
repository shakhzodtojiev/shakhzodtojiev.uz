import Link from "next/link";
import type { Topic } from "@/lib/api";
import { copy, type Lang } from "@/lib/copy";

export function TopicFilter({ lang, path, topics, current }: { lang: Lang; path: string; topics: Topic[]; current?: string }) {
  if (topics.length === 0) return null;
  const t = copy[lang];
  const items = [{ slug: undefined, name: t.allTopics }, ...topics];
  return (
    <nav className="topics" aria-label={t.topics}>
      {items.map(({ slug, name }) => (
        <Link
          key={name}
          href={slug ? `${path}?topic=${slug}` : path}
          scroll={false}
          aria-current={slug === current ? "true" : undefined}
        >
          {name}
        </Link>
      ))}
    </nav>
  );
}
