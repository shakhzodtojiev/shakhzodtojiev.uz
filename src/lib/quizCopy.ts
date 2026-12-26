import type { Lang } from "./copy";

const uz = {
  lead: "Bilimingizni sinang. Hisob ochish shart emas, natija shu zahoti chiqadi.",
  count: (n: number) => `${n} ta savol`,
  question: (n: number, of: number) => `${n}-savol, jami ${of} ta`,
  submit: "Javoblarni tekshirish",
  sending: "Tekshirilmoqda",
  private: "Javoblaringiz saqlanmaydi.",
  missing: "Bu savolga javob tanlang.",
  someMissing: (n: number) => `Yana ${n} ta savolga javob bering.`,
  score: (n: number, of: number) => `${of} tadan ${n} tasi to‘g‘ri`,
  right: "To‘g‘ri",
  wrong: "Noto‘g‘ri",
  rightAnswer: "to‘g‘ri javob",
  yourAnswer: "sizning javobingiz",
  again: "Qayta yechish",
  all: "Boshqa testlar",
  tooMany: "Juda ko‘p urinish bo‘ldi. Birozdan keyin yana tekshiring.",
  failed: "Javoblar tekshirilmadi. Sahifani yangilab, qaytadan yechib ko‘ring.",
};

const en: typeof uz = {
  lead: "Test what you know. No account needed, and the result shows at once.",
  count: (n: number) => `${n} ${n === 1 ? "question" : "questions"}`,
  question: (n: number, of: number) => `Question ${n} of ${of}`,
  submit: "Check my answers",
  sending: "Checking",
  private: "Your answers aren’t stored.",
  missing: "Pick an answer to this question.",
  someMissing: (n: number) => `${n} more ${n === 1 ? "question needs" : "questions need"} an answer.`,
  score: (n: number, of: number) => `${n} of ${of} right`,
  right: "Right",
  wrong: "Wrong",
  rightAnswer: "right answer",
  yourAnswer: "your answer",
  again: "Take it again",
  all: "More quizzes",
  tooMany: "Too many tries. Check again in a while.",
  failed: "The answers were not checked. Reload the page and try again.",
};

export const quizCopy: Record<Lang, typeof uz> = { uz, en };
