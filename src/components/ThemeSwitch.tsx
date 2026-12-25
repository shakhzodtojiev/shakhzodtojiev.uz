"use client";

import { useState } from "react";
import { copy, type Lang } from "@/lib/copy";
import { barColor, THEME_COOKIE, THEMES, type Theme } from "@/lib/theme";

const YEAR = 60 * 60 * 24 * 365;

const ICONS: Record<Theme, string> = {
  system: "M4 5h16v11H4zM9 20h6M12 16v4",
  light: "M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.4 1.4M17.6 17.6 19 19M19 5l-1.4 1.4M6.4 17.6 5 19",
  dark: "M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z",
};

function apply(theme: Theme) {
  const root = document.documentElement;
  if (theme === "system") delete root.dataset.theme;
  else root.dataset.theme = theme;

  document.querySelectorAll<HTMLMetaElement>('meta[name="theme-color"]').forEach((meta) => {
    meta.content = barColor(theme, meta.media.includes("dark") ? "dark" : "light");
  });

  // The choice lives in a cookie, so the server sends the page in the right colors at once.
  const age = theme === "system" ? 0 : YEAR;
  const secure = location.protocol === "https:" ? "; Secure" : "";
  document.cookie = `${THEME_COOKIE}=${theme}; Path=/; Max-Age=${age}; SameSite=Lax${secure}`;
}

export function ThemeSwitch({ lang, initial }: { lang: Lang; initial: Theme }) {
  const [theme, setTheme] = useState(initial);
  const t = copy[lang];

  return (
    <fieldset className="theme">
      <legend>{t.theme}</legend>
      {THEMES.map((value) => (
        <label key={value}>
          <input
            type="radio"
            name="theme"
            value={value}
            checked={theme === value}
            onChange={() => {
              setTheme(value);
              apply(value);
            }}
          />
          <span title={t.themes[value]}>
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d={ICONS[value]} />
            </svg>
            <span className="hidden">{t.themes[value]}</span>
          </span>
        </label>
      ))}
    </fieldset>
  );
}
