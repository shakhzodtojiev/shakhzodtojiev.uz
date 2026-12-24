import type { ReactNode } from "react";
import Markdown from "react-markdown";

type Node = { type: string; value?: string; url?: string; children?: Node[] };

/** Matndagi https://... manzillarni havolaga aylantiradi. */
function autolink(node: Node) {
  if (!node.children || node.type === "link") return;
  node.children = node.children.flatMap((child) => {
    autolink(child);
    if (child.type !== "text") return [child];
    return child.value!.split(/(https?:\/\/[^\s<>]+)/).flatMap((part, i) => {
      if (i % 2 === 0) return part ? [{ type: "text", value: part }] : [];
      let url = part;
      // Gap oxiridagi nuqta va ochilmagan qavs manzilga kirmaydi.
      while (/[.,:;!?'"”’»]$/.test(url) || (url.endsWith(")") && !url.includes("("))) url = url.slice(0, -1);
      const tail = part.slice(url.length);
      return [{ type: "link", url, children: [{ type: "text", value: url }] }, ...(tail ? [{ type: "text", value: tail }] : [])];
    });
  });
}

/**
 * Izohlar begona odamlardan keladi, shuning uchun qisqa matndan ulkan sahifa yasaydigan imkoniyatlar yo'q:
 * jadval va izohraqam (remark-gfm) ulanmagan, takror ishlatiladigan havola nomlari o'chirilgan.
 */
function small(this: { data: () => object }) {
  const data = this.data() as { micromarkExtensions?: object[] };
  (data.micromarkExtensions ??= []).push({ disable: { null: ["definition"] } });
  return autolink;
}

/** Ichma-ich iqtibos va ro'yxat 10 qavatdan oshmaydi: ">" dan 2000 tasi butun sahifani yiqitadi. */
const flatten = (text: string) =>
  text.replace(/^((?:[ \t]*(?:>|(?:[-*+]|\d{1,9}[.)])(?=[ \t]))){10})(?:[ \t]*(?:>|(?:[-*+]|\d{1,9}[.)])(?=[ \t])))+/gm, "$1");

const Link = ({ href, children }: { href?: string; children?: ReactNode }) => (
  <a href={href} rel="nofollow ugc noopener">
    {children}
  </a>
);

/** Izohda matn, kod, ro'yxat va havola ishlaydi. Sarlavha oddiy gap, rasm esa havola bo'lib chiqadi. */
function render(text: string) {
  return Markdown({
    children: flatten(text),
    remarkPlugins: [small],
    components: {
      ...{ h1: "p", h2: "p", h3: "p", h4: "p", h5: "p", h6: "p" },
      a: ({ href, children }) => <Link href={href}>{children}</Link>,
      img: ({ src, alt }) => <Link href={typeof src === "string" ? src : undefined}>{alt || String(src)}</Link>,
    },
  });
}

export function CommentText({ text }: { text: string }) {
  let content: ReactNode;
  try {
    content = render(text);
  } catch {
    // Bitta buzuq izoh maqolani yopib qo'ymaydi: u oddiy matn bo'lib chiqadi.
    content = <p>{text}</p>;
  }
  return <div className="prose comment-text">{content}</div>;
}
