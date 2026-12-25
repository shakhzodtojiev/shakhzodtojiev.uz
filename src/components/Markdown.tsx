import ReactMarkdown from "react-markdown";
import rehypeHighlight from "rehype-highlight";
import remarkGfm from "remark-gfm";

/** HTML in the text is ignored, only Markdown works. # also becomes an h2, so the page keeps a single h1. */
export function Markdown({ text }: { text: string }) {
  return (
    <div className="prose">
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        rehypePlugins={[rehypeHighlight]}
        components={{
          h1: "h2",
          img: ({ src, alt }) => <img src={src} alt={alt ?? ""} loading="lazy" />,
          table: ({ children }) => (
            <div className="table">
              <table>{children}</table>
            </div>
          ),
        }}
      >
        {text}
      </ReactMarkdown>
    </div>
  );
}
