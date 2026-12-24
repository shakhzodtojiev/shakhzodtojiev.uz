import ReactMarkdown from "react-markdown";
import rehypeHighlight from "rehype-highlight";
import remarkGfm from "remark-gfm";

/** Matndagi HTML ishlamaydi, faqat Markdown. Sahifada bitta h1 bo'lishi uchun # ham h2 bo'ladi. */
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
