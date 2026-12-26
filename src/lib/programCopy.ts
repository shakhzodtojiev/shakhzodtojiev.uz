import type { Lang } from "./copy";

const uz = {
  lead: "Kodi ochiq, bepul dasturlar: nima qiladi, qanday o‘rnatiladi. Oxirida o‘zingizni sinab ko‘rasiz.",
  replaces: "O‘rnini bosadi",
  license: "Litsenziya",
  site: "Rasmiy sayti",
  code: "Kodi",
  install: "O‘rnatish",
  tested: (version: string, date: string) => `Qadamlar ${version} versiyasida ishlatib ko‘rilgan, ${date}.`,
  quiz: "O‘zingizni sinang",
  quizText: "Savollar shu sahifadagi narsalar haqida. Natija shu zahoti chiqadi.",
  solve: "Testni yechish",
  video: "Video dars",
  watch: "Videoni ko‘rish",
  other: "Boshqa dasturlar",
  back: (title: string) => `${title} sahifasiga qaytish`,
};

const en: typeof uz = {
  lead: "Free programs with open code: what they do and how to install them. At the end you can test yourself.",
  replaces: "Takes the place of",
  license: "License",
  site: "Official site",
  code: "Source code",
  install: "Installation",
  tested: (version: string, date: string) => `These steps were tried on version ${version}, ${date}.`,
  quiz: "Test yourself",
  quizText: "The questions are about what’s on this page. The result shows at once.",
  solve: "Take the quiz",
  video: "Video lesson",
  watch: "Watch the video",
  other: "More programs",
  back: (title: string) => `Back to ${title}`,
};

export const programCopy: Record<Lang, typeof uz> = { uz, en };
