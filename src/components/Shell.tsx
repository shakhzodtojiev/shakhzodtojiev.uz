import "@fontsource-variable/archivo/standard.css";
import "@/app/globals.css";
import type { Viewport } from "next";
import type { ReactNode } from "react";
import { copy, type Lang } from "@/lib/copy";

export const siteViewport: Viewport = {
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#ececea" },
    { media: "(prefers-color-scheme: dark)", color: "#1b1c1e" },
  ],
};

export function Shell({ lang, children }: { lang: Lang; children: ReactNode }) {
  return (
    <html lang={lang}>
      <head>
        {/* Saytning o'z qorong'i ko'rinishi bor, Dark Reader ranglarni qayta bo'yamaydi. */}
        <meta name="darkreader-lock" content="true" />
      </head>
      <body>
        <a className="skip" href="#main">
          {copy[lang].skip}
        </a>
        {children}
      </body>
    </html>
  );
}
