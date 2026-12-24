# shakhzodtojiev.uz

Shaxsiy sayt: maqolalar va ularga izohlar, yangiliklar, loyihalar va aloqa formasi, o‘zbek va ingliz tilida. Hamma mazmun admin paneldan boshqariladi, forma orqali kelgan xabarlar ham o‘sha yerga tushadi.

| Qism | Texnologiya | Joyi |
| --- | --- | --- |
| Sayt | Next.js 16, React 19 | `src/` |
| API va admin panel | Django 6, DRF | `backend/` |
| Baza | PostgreSQL 18 | Docker volume |

## Ishga tushirish

`.env` faylida ikkita parolni to‘ldiring, qolgani tayyor.

```sh
cp .env.example .env
docker compose up -d --build
docker compose exec django python manage.py createsuperuser
```

- Sayt: http://localhost:3100
- Admin panel: http://localhost:8100/admin/

Birinchi ishga tushganda jadvallar va boshlang‘ich matnlar o‘zi yuklanadi. Admin paneldagi o‘zgarish saytda bir daqiqa ichida ko‘rinadi.

## Admin panel

| Bo‘lim | Nima qilinadi |
| --- | --- |
| Maqola va yangiliklar | Matn Markdown’da yoziladi. “Saytda ko‘rinsin” belgisi yo‘q bo‘lsa, bu qoralama. “Ko‘rib chiqish” havolasi qoralamani saytdagi ko‘rinishida ochadi va 7 kun ishlaydi. Kelajakdagi vaqt qo‘yilsa, maqola o‘sha paytda chiqadi. |
| Loyihalar | Belgi qo‘yilsa ko‘rinadi, olinsa yashirinadi. Birorta loyiha ko‘rinmasa, bo‘lim ham chiqmaydi. |
| Yo‘nalishlar | Bosh sahifadagi tugmalar. Ostida hech narsa yo‘q yo‘nalish tugma bo‘lmaydi. |
| Rasmlar | Maqola ichiga qo‘yiladigan rasmlar. Yuklangach, maqolaga qo‘yiladigan yozuvni beradi. |
| Bosh sahifa | Undagi katta gap, tanishtiruv va rasm. |

Inglizchasi yozilmagan matn ingliz sahifada o‘zbekcha chiqadi. Rasmlar kichraytiriladi va ichidagi joylashuv ma’lumoti o‘chiriladi. Yangi maqolalar `/feed.xml` manzilida RSS orqali ham o‘qiladi.

## Hisoblar va profillar

Har kim `/royxat` sahifasida hisob ochadi, `/sozlamalar` da profilini, rasmini, emailini, parolini, kirish usullarini va qurilmalarini boshqaradi, hisobini o‘chira oladi. Ochiq profil `/profil/login` manzilida turadi va qidiruvga chiqmaydi. Inglizchasi `/en/signup`, `/en/settings`, `/en/members/login`.

Kirish usullari: login va parol, Google, Telegram, GitHub va email kodi. Oxirgi to‘rttasi kaliti qo‘yilgandan keyin ko‘rinadi:

| Usul | Kalit qayerdan olinadi | Qaytish manzili |
| --- | --- | --- |
| Google | Google Cloud Console, Google Auth Platform, Clients (Web application) | `https://shakhzodtojiev.uz/auth/google/callback` |
| Telegram | @BotFather, bot, Login Widget | `https://shakhzodtojiev.uz/auth/telegram/callback` va `https://shakhzodtojiev.uz` |
| GitHub | Settings, Developer settings, OAuth Apps | `https://shakhzodtojiev.uz/auth/github/callback` |
| Email | Google hisobi, App passwords | |

Kalitlarni serverdagi skript so‘raydi, `.env` ga yozadi va saytni yangilaydi:

```sh
ssh -t my-server 'bash /var/www/shakhzodtojiev.uz/src/ops/kalitlar.sh'
```

Admin panelning “Foydalanuvchilar” bo‘limida hisoblarni qidirish, tahrirlash, bloklash, parolini yangilash, qurilmalaridan chiqarish va o‘chirish mumkin. O‘z hisobingiz yuqoridagi “Mening profilim” havolasida.

Saytga kirish admin panelga kirishdan alohida: saytdagi kalit bilan admin panel ochilmaydi. Parollar va kalitlarning o‘zi emas, izi saqlanadi.

## Izohlar

Maqolalar tagida izoh yoziladi, yangiliklarga yozilmaydi. Hisobi bor odam izoh qoldiradi, boshqalarnikiga javob beradi, o‘zinikini tahrirlaydi va o‘chiradi. Kirmagan odam “Kirish” orqali o‘tib, shu maqolaga qaytadi. Matnda Markdown’ning oddiy qismi ishlaydi: kod, ro‘yxat, iqtibos, havola.

- **Yashirish:** admin panelning “Izohlar” bo‘limida yoki saytga admin hisobi bilan kirib, izoh tagidagi “Yashirish” tugmasida.
- **Bloklangan odam:** izohlari ham ko‘rinmaydi, blokdan chiqarilsa qaytadi.
- **Yopish:** maqolaning “Izoh yozish ochiq” belgisi olinsa, yozilganlari qoladi, yangisi qabul qilinmaydi.

Bir odam soatiga 30 tagacha izoh yuboradi yoki o‘zgartiradi, bitta izohga 50 tagacha javob yoziladi.

## Kod ustida ishlash

```sh
docker compose up -d db django
pnpm install
DJANGO_API_URL=http://localhost:8100/api/v1 pnpm dev
```

Tekshirish:

```sh
pnpm type-check
docker compose exec django python manage.py test
```

## Serverga qo‘yish

Kompyuterda, `master` branchda:

```sh
./ops/deploy.sh my-server
```

`my-server` server nomi, `~/.ssh/config` faylidan olinadi. Skript oxirgi commitni serverga yuboradi, parollarni birinchi safar o‘zi yaratadi, Docker’ni ishga tushiradi, HTTPS sertifikatini oladi va nginx’ga saytni qo‘shadi. Domen avval shu serverga qaragan bo‘lishi kerak. Sertifikatni serverdagi certbot o‘zi yangilab turadi. Keyingi yangilanishlar ham shu buyruq bilan chiqadi.

Serverda hammasi `/var/www/shakhzodtojiev.uz` ichida: `.env` parollar, `src` kod. Konteynerlar faqat `127.0.0.1:3100` va `127.0.0.1:8100` da ochiladi. Boshqa saytlarning fayl va konteynerlariga tegilmaydi, nginx sozlamasi xato bo‘lsa, avvalgisi qaytadi.

Admin panel serverda /admin/ da emas: skript birinchi safar `boshqaruv-1a2b3c4d` ko‘rinishidagi manzil yaratadi, `.env` fayliga `ADMIN_PATH` nomi bilan yozadi va oxirida ko‘rsatadi. Boshqa nom xohlasangiz, `.env` ichida o‘zgartirib, `ops/server.sh` ni qayta ishga tushiring.

Himoya: HTTP’dan HTTPS’ga o‘tish, HSTS, Content-Security-Policy, kirish, ro‘yxatdan o‘tish va xat yuborishda so‘rovlar cheklovi, bazaga faqat Django yetadigan yopiq tarmoq.

Nusxalar: `backup` konteyneri har kuni bazadan va yuklangan rasmlardan nusxa oladi. `/var/www/shakhzodtojiev.uz/backups` papkasida bazaning oxirgi 14 ta, rasmlarning oxirgi 3 ta nusxasi turadi. 26 soatdan yangi nusxa bo‘lmasa, konteyner `unhealthy` ko‘rinadi. Nusxadan tiklash hozirgi mazmunni almashtiradi:

```sh
cd /var/www/shakhzodtojiev.uz/src
sudo cat ../backups/baza-2026-12-24.dump | docker compose --env-file ../.env exec -T db pg_restore -U shakhzodtojiev -d shakhzodtojiev --clean --if-exists
```

Rasmlarni tiklash:

```sh
cat ../backups/rasmlar-2026-12-24.tar.gz | docker compose --env-file ../.env exec -T django tar -xzf - -C /app/media
```

Admin panelga kirish uchun bir marta:

```sh
ssh -t my-server 'cd /var/www/shakhzodtojiev.uz/src && docker compose --env-file ../.env exec django python manage.py createsuperuser'
```
