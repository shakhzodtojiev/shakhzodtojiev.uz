export type Lang = "uz" | "en";
export type Kind = "article" | "news" | "discussion";
export type Section = "home" | Kind | "course" | "quiz" | "program" | "contribute" | "ranking" | "projects";

export const SITE_URL = "https://shakhzodtojiev.uz";

/** The words are the same in both languages, only /en is added. next.config.ts redirects the old Uzbek addresses. */
export const PATHS: Record<Lang, Record<Section, string>> = {
  uz: {
    home: "/",
    article: "/articles",
    news: "/news",
    discussion: "/community",
    course: "/lessons",
    quiz: "/quizzes",
    program: "/open-source",
    contribute: "/contribute",
    ranking: "/ranking",
    projects: "/projects",
  },
  en: {
    home: "/en",
    article: "/en/articles",
    news: "/en/news",
    discussion: "/en/community",
    course: "/en/lessons",
    quiz: "/en/quizzes",
    program: "/en/open-source",
    contribute: "/en/contribute",
    ranking: "/en/ranking",
    projects: "/en/projects",
  },
};

export type AccountPage = "login" | "signup" | "forgot" | "settings" | "member";

export const ACCOUNT: Record<Lang, Record<AccountPage, string>> = {
  uz: { login: "/login", signup: "/signup", forgot: "/password", settings: "/settings", member: "/members" },
  en: { login: "/en/login", signup: "/en/signup", forgot: "/en/password", settings: "/en/settings", member: "/en/members" },
};

export const COMMENTS = "#comments";
export const COMMENTS_TITLE = "comments-title";

/** Someone who went to sign in from an article, a community topic, a quiz or the ranking returns there. No other address is accepted. */
export const safeNext = (value: unknown) =>
  typeof value === "string" && /^(\/en)?\/((articles|community|quizzes)\/[\w-]+|ranking)$/.test(value) ? value : undefined;

/** Where the sign-in leads back to: the comments, on pages that have them. */
export const backTo = (next: string) => (/^(\/en)?\/(articles|community)\//.test(next) ? next + COMMENTS : next);

export const withNext = (path: string, next?: string) => (next ? `${path}${path.includes("?") ? "&" : "?"}next=${next}` : path);

export const otherLang = (lang: Lang): Lang => (lang === "uz" ? "en" : "uz");

const uz = {
  skip: "Asosiy matnga o‘tish",
  menu: "Bo‘limlar",
  language: "English",
  theme: "Ko‘rinish",
  themes: { system: "Tizim bo‘yicha", light: "Yorug‘", dark: "Qorong‘i" },
  sections: { article: "Maqolalar", news: "Yangiliklar", discussion: "Hamjamiyat", course: "Darslar", quiz: "Testlar", program: "Open source", contribute: "Hissa qo‘shing", ranking: "Reyting", projects: "Loyihalar" },
  empty: {
    article: "Birinchi maqola hali chiqmagan.",
    news: "Birinchi yangilik hali chiqmagan.",
    discussion: "Birinchi mavzu hali ochilmagan.",
    course: "Birinchi kurs hali chiqmagan.",
    quiz: "Birinchi test hali chiqmagan.",
    program: "Birinchi dastur hali chiqmagan.",
    projects: "Loyihalar hali qo‘shilmagan.",
  },
  all: { article: "Hamma maqolalar", news: "Hamma yangiliklar", discussion: "Hamma mavzular", course: "Hamma kurslar", quiz: "Hamma testlar", program: "Hamma dasturlar", contribute: "Hamma topshiriqlar" },
  more: { article: "Boshqa maqolalar", news: "Boshqa yangiliklar", discussion: "Boshqa mavzular" },
  community: "Mavzuni men ochaman, hisobi bor har kim fikrini yozishi mumkin.",
  newTopic: "Yangi mavzu ochish",
  comments: (n: number) => (n ? `${n} ta izoh` : "Hali izoh yo‘q"),
  lastComment: (date: string) => `oxirgisi ${date}`,
  topics: "Yo‘nalishlar",
  allTopics: "Hammasi",
  minutes: (n: number) => `${n} daqiqa`,
  draft: "Qoralama. Bu sahifani faqat havolasi bor odam ko‘radi.",
  onlyUzbek: "",
  newer: "Yangiroqlari",
  older: "Oldingilari",
  page: (n: number, of: number) => `${n}-sahifa, jami ${of} ta`,
  about: "Men haqimda",
  photo: "Shakhzod Tojiev tog‘lar oldida",
  write: "Loyihangizni yozing",
  code: "Kodini ko‘rish",
  site: "Saytni ochish",
  status: { live: "Ishlab turibdi", open: "Ochiq kod", building: "Ishlanmoqda" },
  contactText:
    "Nima qurmoqchi ekaningizni ikki-uch gapda yozing. Javobni Telegram yoki email orqali yuboraman.",
  name: "Ismingiz",
  contact: "Telegram yoki email",
  text: "Xabar",
  send: "Xabarni yuborish",
  sending: "Yuborilmoqda",
  sent: "Xabaringiz yetib keldi. Siz qoldirgan manzilga javob yozaman.",
  nameMissing: "Ismingizni yozing.",
  contactMissing: "Javob yozishim uchun Telegram yoki email qoldiring.",
  textMissing: "Xabar matnini yozing.",
  tooMany: "Bir soatda 5 tagacha xabar yuborish mumkin. Keyinroq yana yuboring.",
  failed: "Xabar yuborilmadi. Birozdan keyin yana yuboring.",
  missing: "Bunday sahifa yo‘q",
  missingText: "Havola eskirgan yoki manzil xato yozilgan.",
  goHome: "Bosh sahifani ochish",
  down: "Sahifa mazmuni yuklanmadi",
  downText: "Birozdan keyin sahifani yangilang.",
  reload: "Qayta yuklash",
};

const en: typeof uz = {
  skip: "Skip to content",
  menu: "Sections",
  language: "O‘zbekcha",
  theme: "Appearance",
  themes: { system: "Same as system", light: "Light", dark: "Dark" },
  sections: { article: "Articles", news: "News", discussion: "Community", course: "Lessons", quiz: "Quizzes", program: "Open source", contribute: "Contribute", ranking: "Ranking", projects: "Projects" },
  empty: {
    article: "The first article isn’t out yet.",
    news: "No news yet.",
    discussion: "No topic has been opened yet.",
    course: "The first course isn’t out yet.",
    quiz: "The first quiz isn’t out yet.",
    program: "The first program isn’t out yet.",
    projects: "No projects here yet.",
  },
  all: { article: "All articles", news: "All news", discussion: "All topics", course: "All courses", quiz: "All quizzes", program: "All programs", contribute: "All tasks" },
  more: { article: "More articles", news: "More news", discussion: "More topics" },
  community: "I open the topics, and anyone with an account can join in.",
  newTopic: "Open a new topic",
  comments: (n: number) => (n ? `${n} ${n === 1 ? "comment" : "comments"}` : "No comments yet"),
  lastComment: (date: string) => `latest on ${date}`,
  topics: "Topics",
  allTopics: "Everything",
  minutes: (n: number) => `${n} min read`,
  draft: "Draft. Only people with this link can see the page.",
  onlyUzbek: "This one is only in Uzbek so far.",
  newer: "Newer",
  older: "Older",
  page: (n: number, of: number) => `Page ${n} of ${of}`,
  about: "About me",
  photo: "Shakhzod Tojiev in front of mountains",
  write: "Write about your project",
  code: "See the code",
  site: "Open the site",
  status: { live: "Running", open: "Open source", building: "In progress" },
  contactText:
    "Tell me in two or three sentences what you want to build. I’ll reply on Telegram or by email.",
  name: "Your name",
  contact: "Telegram or email",
  text: "Message",
  send: "Send message",
  sending: "Sending",
  sent: "Your message has arrived. I’ll reply to the address you left.",
  nameMissing: "Enter your name.",
  contactMissing: "Leave a Telegram name or an email so I can reply.",
  textMissing: "Write your message.",
  tooMany: "You can send up to 5 messages an hour. Send this one later.",
  failed: "The message was not sent. Try again in a moment.",
  missing: "This page doesn’t exist",
  missingText: "The link is old or the address has a typo.",
  goHome: "Open the home page",
  down: "The page content did not load",
  downText: "Refresh the page in a moment.",
  reload: "Reload",
};

export const copy: Record<Lang, typeof uz> = { uz, en };

const dates: Record<Lang, Intl.DateTimeFormat> = {
  uz: new Intl.DateTimeFormat("uz-Latn-UZ", { dateStyle: "long", timeZone: "Asia/Tashkent" }),
  en: new Intl.DateTimeFormat("en-GB", { dateStyle: "long", timeZone: "Asia/Tashkent" }),
};

const times: typeof dates = {
  uz: new Intl.DateTimeFormat("uz-Latn-UZ", { dateStyle: "long", timeStyle: "short", timeZone: "Asia/Tashkent" }),
  en: new Intl.DateTimeFormat("en-GB", { dateStyle: "long", timeStyle: "short", timeZone: "Asia/Tashkent" }),
};

export const formatTime = (iso: string, lang: Lang) => times[lang].format(new Date(iso));

export const formatDate = (iso: string, lang: Lang) => dates[lang].format(new Date(iso));
