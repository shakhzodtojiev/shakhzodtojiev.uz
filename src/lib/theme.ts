export const THEMES = ["system", "light", "dark"] as const;
export type Theme = (typeof THEMES)[number];

export const THEME_COOKIE = "theme";

const FLOOR = { light: "#ececea", dark: "#1b1c1e" };

export const toTheme = (value?: string): Theme => (value === "light" || value === "dark" ? value : "system");

/** The color of the browser's toolbar when the device is in the given `scheme`. */
export const barColor = (theme: Theme, scheme: "light" | "dark") => FLOOR[theme === "system" ? scheme : theme];
