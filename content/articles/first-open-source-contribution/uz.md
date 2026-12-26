Open source dasturni hamma birga quradi: kimdir kod yozadi, kimdir tarjima qiladi, kimdir xatoni topib aytadi. Birinchi hissani qo‘shish uchun zo‘r dasturchi bo‘lish shart emas. Bitta so‘zni to‘g‘rilash ham haqiqiy hissa.

Bu qo‘llanmada butun yo‘lni bosib o‘tamiz: topshiriq tanlashdan o‘zgarishingiz qabul qilinguncha. Sizga brauzer va GitHub’dagi bepul hisob yetadi. Hisob [github.com](https://github.com/signup) saytida ochiladi.

## Beshta so‘z

GitHub’da shu so‘zlar ko‘p uchraydi, ularni bilsangiz qolgani oson:

- **Repository** (qisqasi repo): loyihaning hamma fayllari va ularning tarixi turadigan joy.
- **Issue:** topshiriq, xato yoki savol yozilgan sahifa.
- **Fork:** birovning reposidan o‘z hisobingizga olingan nusxa. Unda bemalol o‘zgartirasiz, asl loyihaga hech narsa bo‘lmaydi.
- **Commit:** saqlangan bitta o‘zgarish va unga yozilgan qisqa izoh.
- **Pull request** (qisqasi PR): “mana o‘zgarishim, loyihaga qo‘shing” degan so‘rov.

## 1. Topshiriq tanlang

[Hissa qo‘shing](/contribute) sahifasida o‘zbek tilini biladigan odam bajara oladigan topshiriqlar turadi. Birinchi marta “Brauzerning o‘zida” deb belgilanganini oling.

O‘zingiz ishlatadigan dasturdan ham boshlasa bo‘ladi. Uning GitHub sahifasida **Issues** bo‘limini oching va `good first issue` belgisi borlarini qidiring: loyiha egalari yangi kelganlarga mos ishlarni shunday belgilaydi.

## 2. Qoidalarini o‘qing

Ko‘p loyihada `CONTRIBUTING.md` degan fayl bor. Unda o‘zgarishni qanday yuborish yozilgan. Besh daqiqa vaqt ketadi, lekin ishingiz qaytib kelmaydi.

Tarjima qilsangiz, bitta narsaga alohida qarang: loyiha sun’iy intellekt tarjimasini qabul qiladimi? Ko‘plari qabul qilmaydi, chunki ularga tilni biladigan odam kerak.

## 3. Ishni olganingizni ayting

Topshiriq sahifasiga qisqa izoh yozing, shunda boshqa odam o‘sha ishni boshlab qo‘ymaydi. Ko‘p loyihada ingliz tilida yoziladi:

```
Hi! I'd like to work on this.
```

O‘zbeklarning loyihasida o‘zbekcha yozsangiz bo‘ladi. Loyiha qoidasida boshqacha aytilmagan bo‘lsa, ruxsat kutib o‘tirmaysiz, ishni boshlayverasiz.

## 4. Faylni o‘zgartiring

Kichik o‘zgarish uchun kompyuteringizga hech narsa o‘rnatmaysiz:

1. GitHub’ga kirib, kerakli faylni oching va qalam belgisini bosing.
2. GitHub o‘zgartirish uchun nusxa kerakligini aytadi. **Fork this repository** ni bosing.
3. Matnni o‘zgartiring. Faqat topshiriqqa tegishli joyga teging, boshqa narsani yo‘l-yo‘lakay “tuzatib” ketmang.
4. **Commit changes...** ni bosing va nima qilganingizni bir qatorda yozing, masalan: `Fix a typo in the Uzbek translation`.
5. **Propose changes** ni bosing.

## 5. Pull request oching

Endi GitHub o‘zgarishingizni ko‘rsatadi: qizil rang eski qator, yashil rang yangisi. Hammasi to‘g‘ri bo‘lsa, sarlavha va izoh yozing.

Izohda ikki narsa bo‘lsin: nimani o‘zgartirdingiz va qanday tekshirdingiz. Topshiriq raqamini ham qo‘shing:

```
Adds three brand names that must stay as they are.
Checked on the converter page.

Closes #103
```

`Closes #103` yozuvi foydali: o‘zgarish qabul qilinsa, 103-topshiriq o‘zi yopiladi. Oxirida **Create pull request** ni bosing.

## 6. Javobni kuting

Loyihani ham ko‘pincha ko‘ngillilar yuritadi, javob bir necha kundan keyin kelishi mumkin. Odatda uchta natijadan biri bo‘ladi:

- **Qabul qilinadi** (merged). Tabriklaymiz, kodingiz endi loyihaning ichida.
- **O‘zgartirish so‘raladi.** Bu yaxshi belgi: ishingizni o‘qib chiqishgan. O‘sha faylni o‘z nusxangizda, o‘sha branch’da yana o‘zgartirasiz, PR o‘zi yangilanadi. Yangisini ochmaysiz.
- **Rad etiladi.** Sababini o‘qing va xafa bo‘lmang, bu hammada bo‘ladi.

Ikki haftacha jimlik bo‘lsa, bir marta muloyim eslatib qo‘ysangiz bo‘ladi.

## Kattaroq ish bo‘lsa: kompyuterda

Bir nechta fayl o‘zgarsa yoki dasturni ishga tushirib tekshirish kerak bo‘lsa, Git bilan qilasiz. Avval loyiha sahifasida **Fork** ni bosing, keyin nusxangizni yuklab oling. `NOMINGIZ` va `LOYIHA` o‘rniga o‘zingiznikini yozasiz:

```sh
git clone https://github.com/NOMINGIZ/LOYIHA.git
cd LOYIHA
git switch -c yangi-ozgarish
```

Oxirgi buyruq alohida branch ochadi: o‘zgarishingiz asosiysidan ajralib turadi. Fayllarni o‘zgartirib bo‘lgach:

```sh
git diff
git add .
git commit -m "Fix a typo in the Uzbek translation"
git push -u origin yangi-ozgarish
```

`git diff` nimani o‘zgartirganingizni ko‘rsatadi, uni har safar o‘qib chiqing. `git push` dan keyin GitHub’dagi nusxangizda **Compare & pull request** tugmasi chiqadi, u yog‘i 5-qadamdagidek.

Ayrim loyihalar commit’da imzo so‘raydi (`Signed-off-by`). Unda `git commit` ga `-s` qo‘shasiz: `git commit -s -m "..."`.

## Shu saytda mashq qiling

Saytimning kodi ham ochiq. O‘zingiz ishlatadigan dastur haqida sahifa yozsangiz, u saytda ismingiz bilan chiqadi va birinchi pull request’ingiz ham bo‘ladi. Qanday yozish [shu yerda](/contribute#write-page) turibdi.

Endi o‘zingizni sinang: [5 ta savolli test](/quizzes/first-open-source-contribution).
