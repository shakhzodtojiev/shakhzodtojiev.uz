import type { TaskKind } from "./api";
import type { Lang } from "./copy";

export const REPOSITORY = "https://github.com/shakhzodtojiev/shakhzodtojiev.uz";
/** The part of the page about writing for this site */
export const WRITE = "#write-page";

const kindsUz: Record<TaskKind, string> = { translation: "Tarjima", text: "Matn va hujjat", code: "Kod", test: "Sinab ko‘rish" };
const kindsEn: Record<TaskKind, string> = { translation: "Translation", text: "Texts and docs", code: "Code", test: "Trying things out" };

const uz = {
  lead: "Open source dasturlarni dunyo bo‘ylab ko‘ngillilar yaratadi. Bu yerda o‘zbek tilini biladigan odam bajara oladigan ochiq topshiriqlar turadi.",
  kinds: kindsUz,
  filter: "Topshiriq turlari",
  easy: "Brauzerning o‘zida",
  how: "Topshiriqni boshlashdan oldin uning sahifasida qisqa izoh qoldiring. Shunda ikki kishi bitta ishni qilib qo‘ymaydi.",
  empty: "Hozircha ochiq topshiriq yo‘q.",
  guide: "Birinchi marta qo‘shyapsizmi?",
  guideText: "GitHub’da hisob ochishdan o‘zgarishingiz qabul qilinguncha bo‘lgan yo‘l qadam-baqadam yozilgan.",
  guideLink: "Qo‘llanmani o‘qish",
  write: "Shu saytga sahifa yozing",
  writeText:
    "O‘zingiz ishlatadigan open source dastur haqida yozing. Sahifangiz “Open source” bo‘limida ismingiz bilan chiqadi. Har bir sahifani chiqarishdan oldin o‘zim o‘qib chiqaman.",
  writeSteps: [
    "Dastur nimaligini va o‘rnatish qadamlarini yozasiz. O‘zbekchasi yetarli.",
    "Fayllarni GitHub orqali yuborasiz, namuna tayyor turibdi.",
    "Men o‘qib chiqaman, kerak bo‘lsa savol beraman va saytga chiqaraman.",
  ],
  writeLink: "Yozish qoidalari va namuna",
  suggest: "Yozmasdan, faqat dastur taklif qilish",
  invite: "O‘zingiz ishlatadigan dastur haqida sahifa yozish",
  writtenBy: "Sahifani yozgan",
};

const en: typeof uz = {
  lead: "Open source programs are made by volunteers around the world. These are open tasks that someone who knows Uzbek can do.",
  kinds: kindsEn,
  filter: "Kinds of tasks",
  easy: "All in the browser",
  how: "Before you start, leave a short comment on the task’s own page, so two people don’t do the same work.",
  empty: "There are no open tasks right now.",
  guide: "Is this your first time?",
  guideText: "The whole way, step by step: from opening a GitHub account to having your change accepted.",
  guideLink: "Read the guide",
  write: "Write a page for this site",
  writeText:
    "Write about an open source program you use yourself. Your page appears in the “Open source” section with your name on it. I read every page before it goes out.",
  writeSteps: [
    "You write what the program is and how to install it. Uzbek alone is enough.",
    "You send the files through GitHub. There is a template to start from.",
    "I read it, ask if something is unclear, and publish it.",
  ],
  writeLink: "Rules and the template",
  suggest: "Just suggest a program, without writing",
  invite: "Write a page about a program you use",
  writtenBy: "Written by",
};

export const contributeCopy: Record<Lang, typeof uz> = { uz, en };
