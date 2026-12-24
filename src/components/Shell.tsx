import "@fontsource-variable/archivo/standard.css";
import "@/app/globals.css";
import type { ReactNode } from "react";
import { copy, type Lang } from "@/lib/copy";

export function Shell({ lang, children }: { lang: Lang; children: ReactNode }) {
  return (
    <html lang={lang}>
      <body>
        <a className="skip" href="#main">
          {copy[lang].skip}
        </a>
        {children}
      </body>
    </html>
  );
}
