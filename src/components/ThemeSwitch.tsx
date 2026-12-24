"use client";

import { useState } from "react";
import { copy, type Lang } from "@/lib/copy";
import { barColor, THEME_COOKIE, THEMES, type Theme } from "@/lib/theme";

const YEAR = 60 * 60 * 24 * 365;

function apply(theme: Theme) {
  const root = document.documentElement;
  if (theme === "system") delete root.dataset.theme;
  else root.dataset.theme = theme;

  document.querySelectorAll<HTMLMetaElement>('meta[name="theme-color"]').forEach((meta) => {
    meta.content = barColor(theme, meta.media.includes("dark") ? "dark" : "light");
  });

  // Tanlov cookie'da turadi: server sahifani birdan to'g'ri rangda yuboradi.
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
          <span>{t.themes[value]}</span>
        </label>
      ))}
    </fieldset>
  );
}
