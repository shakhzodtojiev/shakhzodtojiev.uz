# shakhzodtojiev.uz

Shaxsiy sayt. Loyihalar server shkafi ko‘rinishida turadi, matnlar admin paneldan o‘zgaradi, forma orqali kelgan xabarlar ham o‘sha yerga tushadi.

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

Himoya: HTTP’dan HTTPS’ga o‘tish, HSTS, Content-Security-Policy, admin panelga kirishda daqiqasiga 10 ta so‘rov cheklovi, bazaga faqat Django yetadigan yopiq tarmoq.

Baza nusxasi: `backup` konteyneri har kuni bazadan nusxa oladi va oxirgi 14 tasini `/var/www/shakhzodtojiev.uz/backups` papkasida saqlaydi. 26 soatdan yangi nusxa bo‘lmasa, konteyner `unhealthy` ko‘rinadi. Nusxadan tiklash hozirgi mazmunni almashtiradi:

```sh
cd /var/www/shakhzodtojiev.uz/src
sudo cat ../backups/baza-2026-12-24.dump | docker compose --env-file ../.env exec -T db pg_restore -U shakhzodtojiev -d shakhzodtojiev --clean --if-exists
```

Admin panelga kirish uchun bir marta:

```sh
ssh -t my-server 'cd /var/www/shakhzodtojiev.uz/src && docker compose --env-file ../.env exec django python manage.py createsuperuser'
```
