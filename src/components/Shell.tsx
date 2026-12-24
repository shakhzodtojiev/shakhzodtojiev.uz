import "@fontsource-variable/archivo/standard.css";
import "@/app/globals.css";
import type { Viewport } from "next";
import { cookies } from "next/headers";
import type { ReactNode } from "react";
import { copy, type Lang } from "@/lib/copy";
import { barColor, THEME_COOKIE, toTheme } from "@/lib/theme";

export const getTheme = async () => toTheme((await cookies()).get(THEME_COOKIE)?.value);

export async function siteViewport(): Promise<Viewport> {
  const theme = await getTheme();
  return {
    themeColor: [
      { media: "(prefers-color-scheme: light)", color: barColor(theme, "light") },
      { media: "(prefers-color-scheme: dark)", color: barColor(theme, "dark") },
    ],
  };
}

export async function Shell({ lang, children }: { lang: Lang; children: ReactNode }) {
  const theme = await getTheme();
  return (
    <html lang={lang} data-theme={theme === "system" ? undefined : theme}>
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
