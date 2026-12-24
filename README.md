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

1. DNS’da `shakhzodtojiev.uz` va `www` yozuvlarini server IP’siga yo‘naltiring.
2. Serverda `.env` ichida `DJANGO_SECURE_COOKIES=1` qiling, `DJANGO_ALLOWED_HOSTS` va `DJANGO_CSRF_TRUSTED_ORIGINS` qatorlarini oching.
3. `docker compose up -d --build` ni ishga tushiring.
4. `ops/nginx.conf` ni nginx’ga qo‘shing va certbot bilan HTTPS oling.

Portlar faqat `127.0.0.1` da ochiladi, tashqaridan nginx orqali kiriladi.
