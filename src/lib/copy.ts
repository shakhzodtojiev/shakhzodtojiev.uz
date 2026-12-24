export type Lang = "uz" | "en";

export const SITE_URL = "https://shakhzodtojiev.uz";
export const PATHS: Record<Lang, string> = { uz: "/", en: "/en" };

const uz = {
  skip: "Asosiy matnga o‘tish",
  otherLang: "English",
  theme: "Ko‘rinish",
  themes: { system: "Tizim", light: "Yorug‘", dark: "Qorong‘i" },
  projects: "Loyihalar",
  about: "Men haqimda",
  photo: "Shakhzod Tojiev tog‘lar oldida",
  write: "Loyihangizni yozing",
  code: "Kodini ko‘rish",
  site: "Saytni ochish",
  status: { live: "Ishlab turibdi", open: "Ochiq kod", building: "Ishlanmoqda" },
  freeSlot: "Bu joy bo‘sh",
  freeSlotText: "Keyingi loyiha sizniki bo‘lishi mumkin.",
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
  down: "Sahifa mazmuni yuklanmadi",
  downText: "Birozdan keyin sahifani yangilang.",
  reload: "Qayta yuklash",
};

const en: typeof uz = {
  skip: "Skip to content",
  otherLang: "O‘zbekcha",
  theme: "Appearance",
  themes: { system: "System", light: "Light", dark: "Dark" },
  projects: "Projects",
  about: "About me",
  photo: "Shakhzod Tojiev in front of mountains",
  write: "Write about your project",
  code: "See the code",
  site: "Open the site",
  status: { live: "Running", open: "Open source", building: "In progress" },
  freeSlot: "This slot is free",
  freeSlotText: "The next project could be yours.",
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
  down: "The page content did not load",
  downText: "Refresh the page in a moment.",
  reload: "Reload",
};

export const copy: Record<Lang, typeof uz> = { uz, en };
