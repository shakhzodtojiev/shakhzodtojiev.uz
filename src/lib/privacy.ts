import type { Lang } from "./copy";

/** When the site starts storing something new about people, this text is updated in the same change. */
export const PRIVACY: Record<Lang, string> = { uz: "/privacy", en: "/en/privacy" };

export const privacy: Record<Lang, { title: string; lead: string; updated: string; agree: [string, string]; text: string }> = {
  uz: {
    title: "Maxfiylik",
    lead: "Sayt siz haqingizda nimani saqlashi, nega saqlashi va uni qanday o‘chirishingiz.",
    updated: "2026-yil 27-dekabrda yangilangan.",
    agree: ["Hisobingizda nima saqlanishi: ", "maxfiylik sahifasida"],
    text: `
Saytni ro‘yxatdan o‘tmasdan o‘qish mumkin. Reklama yo‘q, tashrifingizni kuzatadigan begona xizmatlar ham yo‘q. Ma’lumotingizni hech kimga sotmayman va reklama uchun bermayman.

## Hisob ochsangiz

- **Login va parol:** ismingiz, loginingiz va yozgan bo‘lsangiz emailingiz saqlanadi. Parolning o‘zi saqlanmaydi, faqat undan parolni qayta tiklab bo‘lmaydigan izi saqlanadi.
- **Google:** faqat ismingiz va Google hisobingizning ID raqami olinadi. Email so‘ralmaydi, pochta, kontakt va fayllaringizga kirish olinmaydi.
- **Telegram va GitHub:** ismingiz, foydalanuvchi nomingiz va hisobingizning ID raqami olinadi.
- **Email kodi:** email manzilingiz saqlanadi. Emailga ketadigan xatlar Google pochta xizmati orqali yuboriladi.

Bu ma’lumot faqat sizni tanib, hisobingizga kiritish va izohingiz yonida ismingizni ko‘rsatish uchun ishlatiladi. Sozlamalarda qo‘shgan rasm, kasb, shahar va havolalaringiz profilingizda chiqadi. Profilni hammadan yashirib qo‘yishingiz mumkin.

Hisobingizga kirgan qurilmalar nomi va oxirgi faollik vaqti saqlanadi. Ularni sozlamalarda ko‘rasiz va istaganingizdan chiqasiz.

## Izoh yoki xabar yozsangiz

- **Izoh:** ismingiz bilan maqola yoki hamjamiyat mavzusi tagida hammaga ko‘rinadi. Uni o‘zingiz tahrirlaysiz yoki o‘chirasiz.
- **Aloqa formasidagi xabar:** ismingiz, qoldirgan manzilingiz va matn menga keladi, saytda chiqmaydi. Ulardan faqat sizga javob yozish uchun foydalanaman.

## Test yechsangiz

- **Hisobsiz:** hech narsa saqlanmaydi.
- **Hisobingizga kirgan bo‘lsangiz:** har bir testdagi birinchi va eng yaxshi natijangiz, urinishlar soni va vaqti saqlanadi. Qaysi javobni tanlaganingiz saqlanmaydi.

Natijalaringizni faqat siz va admin sifatida men ko‘raman. Reytingda qatnashishni o‘zingiz yoqsangiz, ismingiz, ballaringiz va natijalaringiz hammaga ko‘rinadi. Sozlamalarda buni o‘chirasiz yoki hamma natijalaringizni yo‘q qilasiz.

## Rust mashqini bajarsangiz

“Tekshirish” yoki “Ishga tushirish” tugmasini bosganingizda yozgan kodingiz brauzeringizdan to‘g‘ridan to‘g‘ri [Rust Playground](https://play.rust-lang.org) ga yuboriladi va o‘sha yerda ishlaydi. Bu Rust loyihasining ochiq xizmati. U har qanday sayt kabi IP manzilingizni ko‘radi. Tugmani bosmasangiz, u yerga hech narsa ketmaydi.

Kodingiz va mashq yechilgani haqidagi belgi faqat brauzeringizda turadi, bu saytga yuborilmaydi. Kodga parol yoki shaxsiy ma’lumot yozmang.

## Sahifa yozib yuborsangiz

Dastur haqida yozgan sahifangiz saytda ismingiz va GitHub nomingiz bilan chiqadi. Uni GitHub orqali yuborganingiz uchun GitHub’da ham hammaga ko‘rinadi.

## Cookie va server yozuvlari

Sayt cookie’ni uch ish uchun ishlatadi: tanlagan ko‘rinishingizni eslab qolish, hisobingizda qolishingiz (90 kungacha) va kirish paytida 10 daqiqalik tekshiruv. Kuzatuv uchun cookie yo‘q.

Server xavfsizlik uchun so‘rovlarning IP manzili, vaqti va brauzer nomini yozib boradi.

## Ma’lumotni o‘chirish

Sozlamalardagi “Hisobni o‘chirish” bo‘limi profilingiz, rasmingiz, izohlaringiz, test natijalaringiz va kirish ma’lumotingizni butunlay o‘chiradi. Ular zaxira nusxalarda yana ikki haftagacha turadi, keyin u yerdan ham o‘chadi.

Google hisobingizdagi ulanishni Google hisobi sozlamalaridan ham uzishingiz mumkin.

## Savol bo‘lsa

Ma’lumotingiz haqida savol yoki so‘rov bo‘lsa, [bosh sahifadagi aloqa formasi](/#write) orqali yozing. Sayt qoidasi o‘zgarsa, shu sahifa va uning sanasi yangilanadi.
`,
  },
  en: {
    title: "Privacy",
    lead: "What this site keeps about you, why, and how to delete it.",
    updated: "Updated 27 December 2026.",
    agree: ["What your account keeps: ", "see the privacy page"],
    text: `
You can read the site without signing up. There are no ads and no outside services tracking your visit. I don’t sell your data or share it for advertising.

## When you open an account

- **Username and password:** your name, username and, if you give one, your email are kept. The password itself is never stored, only a one-way fingerprint that can’t be turned back into it.
- **Google:** only your name and the ID of your Google account are received. Your email isn’t requested, and the site gets no access to your mail, contacts or files.
- **Telegram and GitHub:** your name, username and account ID are received.
- **Email code:** your email address is kept. Emails are sent through Google’s mail service.

This is used only to recognise you, sign you in and show your name next to your comments. A photo, job, city and links you add in settings appear on your profile, which you can hide from everyone.

The names of your signed-in devices and when they were last active are kept. You can see them in settings and sign any of them out.

## When you write a comment or a message

- **Comment:** it appears under the article or community topic with your name, visible to everyone. You can edit or delete it.
- **Contact form message:** your name, the address you leave and the text reach me and are not shown on the site. I use them only to reply to you.

## When you take a quiz

- **Without an account:** nothing is kept.
- **Signed in:** your first and best result in each quiz, the number of tries and the time are kept. Which answers you picked is not.

Only you, and I as the admin, can see your results. If you choose to join the ranking, everyone sees your name, points and results. In settings you can turn that off or delete all your results.

## When you do a Rust exercise

When you press Check or Run, your browser sends the code you wrote straight to the [Rust Playground](https://play.rust-lang.org), and it runs there. This is a public service of the Rust project. Like any site, it sees your IP address. If you don’t press a button, nothing goes there.

Your code and the mark that you solved an exercise stay in your browser only and aren’t sent to this site. Don’t put passwords or personal data in the code.

## When you send a page

A page you write about a program appears here with your name and GitHub username. Because you send it through GitHub, everyone can see it there too.

## Cookies and server records

Cookies do three jobs here: they remember the appearance you picked, keep you signed in (up to 90 days), and check a sign-in in progress for 10 minutes. None are for tracking.

For security, the server records the IP address, time and browser name of requests.

## Deleting your data

“Delete account” in settings removes your profile, photo, comments, quiz results and sign-in details for good. Backup copies keep them for up to two more weeks, then they are gone from there too.

You can also remove the connection from your Google account settings.

## Questions

If you have a question or a request about your data, write to me through the [contact form on the home page](/en#write). If anything here changes, this page and its date are updated.
`,
  },
};
