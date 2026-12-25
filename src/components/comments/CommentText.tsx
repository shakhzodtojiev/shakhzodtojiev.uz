import type { ReactNode } from "react";
import Markdown from "react-markdown";

type Node = { type: string; value?: string; url?: string; children?: Node[] };

/** Turns https://... addresses in the text into links. */
function autolink(node: Node) {
  if (!node.children || node.type === "link") return;
  node.children = node.children.flatMap((child) => {
    autolink(child);
    if (child.type !== "text") return [child];
    return child.value!.split(/(https?:\/\/[^\s<>]+)/).flatMap((part, i) => {
      if (i % 2 === 0) return part ? [{ type: "text", value: part }] : [];
      let url = part;
      // A period at the end of a sentence and an unopened bracket aren't part of the address.
      while (/[.,:;!?'"”’»]$/.test(url) || (url.endsWith(")") && !url.includes("("))) url = url.slice(0, -1);
      const tail = part.slice(url.length);
      return [{ type: "link", url, children: [{ type: "text", value: url }] }, ...(tail ? [{ type: "text", value: tail }] : [])];
    });
  });
}

/**
 * Comments come from strangers, so features that turn a short text into a huge page are left out:
 * tables and footnotes (remark-gfm) aren't loaded, and reusable link references are turned off.
 */
function small(this: { data: () => object }) {
  const data = this.data() as { micromarkExtensions?: object[] };
  (data.micromarkExtensions ??= []).push({ disable: { null: ["definition"] } });
  return autolink;
}

/** Nested quotes and lists stop at 10 levels: 2000 ">" characters would bring the whole page down. */
const flatten = (text: string) =>
  text.replace(/^((?:[ \t]*(?:>|(?:[-*+]|\d{1,9}[.)])(?=[ \t]))){10})(?:[ \t]*(?:>|(?:[-*+]|\d{1,9}[.)])(?=[ \t])))+/gm, "$1");

const Link = ({ href, children }: { href?: string; children?: ReactNode }) => (
  <a href={href} rel="nofollow ugc noopener">
    {children}
  </a>
);

/** Comments support text, code, lists and links. Headings become plain text and pictures become links. */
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
    // One broken comment doesn't take the article down: it's shown as plain text.
    content = <p>{text}</p>;
  }
  return <div className="prose comment-text">{content}</div>;
}
