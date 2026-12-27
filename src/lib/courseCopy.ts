import type { Lang } from "./copy";

const uz = {
  lead: "Mavzuni noldan boshlab, tartib bilan o‘rganing. Bilganingizni dars oxiridagi testda tekshirasiz.",
  count: (n: number) => `${n} ta dars`,
  labs: (n: number) => `${n} ta mashq`,
  place: (n: number, of: number) => `${n}-dars, jami ${of} ta`,
  lessons: "Darslar",
  quiz: "Dars testi",
  solve: "Dars testini yechish",
  final: "Yakuniy test",
  solveFinal: "Yakuniy testni yechish",
  finalText: "Hamma darslardan keyin bilimingizni tekshiring.",
  previous: "Oldingi dars",
  next: "Keyingi dars",
  back: "Darsga qaytish",
  course: "Kurs",
  other: "Boshqa kurslar",
  draft: "qoralama",
};

const en: typeof uz = {
  lead: "Learn a subject from the beginning, step by step. The quiz at the end of a lesson shows what you remember.",
  count: (n: number) => `${n} ${n === 1 ? "lesson" : "lessons"}`,
  labs: (n: number) => `${n} ${n === 1 ? "exercise" : "exercises"}`,
  place: (n: number, of: number) => `Lesson ${n} of ${of}`,
  lessons: "Lessons",
  quiz: "Lesson quiz",
  solve: "Take the lesson quiz",
  final: "Final quiz",
  solveFinal: "Take the final quiz",
  finalText: "Check what you know after all the lessons.",
  previous: "Previous lesson",
  next: "Next lesson",
  back: "Back to the lesson",
  course: "Course",
  other: "More courses",
  draft: "draft",
};

export const courseCopy: Record<Lang, typeof uz> = { uz, en };
