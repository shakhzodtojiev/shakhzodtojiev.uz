Bu yerda Nextcloud’ni o‘z kompyuteringizda ishga tushirasiz, keyin uni serverga qo‘yish yo‘lini ko‘rasiz. Docker o‘rnatilgan bo‘lishi kerak. Docker hali notanish bo‘lsa, avval [Docker kursini](/lessons/docker-from-zero) o‘qing.

### 1. Papka va parol

`nextcloud` nomli papka oching va unda `.env` faylini yarating. Parolni o‘zingiz o‘ylab toping, unda faqat lotin harflari va raqamlar bo‘lsin:

```text
DB_PASSWORD=ozingizningparolingiz
```

Bu bazaning paroli. Uni hech kimga bermaysiz va brauzerda ham yozmaysiz.

### 2. Compose fayli

Shu papkada `compose.yaml` faylini yarating:

```yaml
services:
  db:
    image: postgres:18
    environment:
      POSTGRES_DB: nextcloud
      POSTGRES_USER: nextcloud
      POSTGRES_PASSWORD: ${DB_PASSWORD:?}
    volumes:
      - db-data:/var/lib/postgresql
    healthcheck:
      test: pg_isready -h 127.0.0.1 -U nextcloud
      interval: 2s
      timeout: 3s
      retries: 30
    restart: unless-stopped

  app:
    image: nextcloud:35-apache
    ports:
      - "127.0.0.1:8080:80"
    environment:
      POSTGRES_HOST: db
      POSTGRES_DB: nextcloud
      POSTGRES_USER: nextcloud
      POSTGRES_PASSWORD: ${DB_PASSWORD:?}
    volumes:
      - files:/var/www/html
    depends_on:
      db:
        condition: service_healthy
    restart: unless-stopped

volumes:
  db-data:
  files:
```

Ikkita servis bor: `db` fayllar haqidagi ma’lumotni, `app` esa fayllarning o‘zini saqlaydi. Ikkalasining ma’lumoti ham volume’da turadi, konteyner o‘chsa ham yo‘qolmaydi. `127.0.0.1` yozilgani uchun Nextcloud’ni hozircha faqat shu kompyuterdan ochasiz.

### 3. Ishga tushiring

```bash
docker compose up -d
```

Birinchi safar image’lar yuklanadi, ular katta. Keyin brauzerda `http://localhost:8080` manzilini oching. Sahifa darrov ochilmasa, yarim daqiqa kutib yangilang.

### 4. Hisobingizni yarating

O‘zingizga nom va kuchli parol yozing va **O‘rnatish** (Install) tugmasini bosing. Bu administrator hisobi bo‘ladi. Bazaga oid maydonlarga tegmang, ular `compose.yaml` dan to‘ldirilgan.

Keyingi sahifa taqvim va pochta kabi ilovalarni taklif qiladi. Hozircha **O‘tkazib yuborish** (Skip) ni bosing, ularni keyin ham qo‘shasiz.

### 5. Birinchi faylni ulashing

1. Fayllar bo‘limini oching: `http://localhost:8080/index.php/apps/files`. Salomlashish oynasi chiqsa, uni yoping.
2. **Yangi** (New) va **Fayllarni yuklash** (Upload files) ni bosib, bitta fayl tanlang.
3. Fayl qatoridagi odam belgisini bosing, o‘ngda ochilgan oynada **Create public link** ni toping va yonidagi `+` ni bosing.

Havola nusxalanadi. Uni brauzerning maxfiy oynasida oching: hisobga kirmasdan ham fayl ko‘rinadi.

### Serverga qo‘yish

Telefoningizdan ham ochilishi uchun Nextcloud doim yoqiq turadigan serverda, domen va HTTPS bilan ishlashi kerak. Server, domen va Caddy qanday sozlanishi [oltinchi Docker darsida](/articles/deploy-docker-compose-to-a-server) yozilgan. Serverda xuddi shu ikki faylni yarating va `compose.yaml` da uch narsani o‘zgartiring, `cloud.example.com` o‘rniga o‘z domeningizni yozing.

`app` dan `ports` qismini olib tashlang va `environment` ga uch qator qo‘shing:

```yaml
      NEXTCLOUD_TRUSTED_DOMAINS: cloud.example.com
      OVERWRITEPROTOCOL: https
      TRUSTED_PROXIES: 172.16.0.0/12
```

`services` ga `caddy` ni qo‘shing:

```yaml
  caddy:
    image: caddy:2
    command: caddy reverse-proxy --from cloud.example.com --to app:80
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - caddy-data:/data
    restart: unless-stopped
```

Oxiridagi `volumes` ro‘yxatiga `caddy-data:` qatorini yozing va `docker compose up -d` ni bajaring.

**Hisobni darhol yarating.** Buni qilmaguningizcha, manzilni ochgan har kim administrator bo‘lib olishi mumkin. Keyin telefoningizga rasmiy Nextcloud ilovasini o‘rnatib, shu manzil bilan kirasiz.

### Zaxira nusxa

Nusxa ikki qismdan iborat: baza va fayllar. Ular bir-biriga mos bo‘lishi uchun avval Nextcloud’ni texnik holatga o‘tkazamiz. Buyruqlar Linux va macOS terminali uchun, Windows’da ularni WSL ichida bajaring:

```bash
docker compose exec -u www-data app php occ maintenance:mode --on
docker compose exec -T db pg_dumpall -U nextcloud > nextcloud.sql
docker compose exec -T app tar -cz -C /var/www/html . > nextcloud-files.tar.gz
docker compose exec -u www-data app php occ maintenance:mode --off
```

Ikkala faylni va `.env` ni boshqa kompyuterga yoki diskka ko‘chirib qo‘ying. Ularda parollaringiz ham bor, shuning uchun ochiq joyga qo‘ymang.

Nega `pg_dump` emas, `pg_dumpall`? Nextcloud o‘rnatilganda bazada o‘ziga alohida foydalanuvchi ochadi. `pg_dump` uni nusxaga qo‘shmaydi, natijada tiklangan Nextcloud bazaga ulana olmaydi. Bu qadamlar sinalganda `pg_dump` nusxasi bilan tiklangan Nextcloud ochilmadi.

Nusxani yangi joyda tiklash uchun `compose.yaml`, `.env` va ikkala nusxani bitta papkaga qo‘ying:

```bash
docker compose up -d --wait db
docker compose exec -T db psql -q -U nextcloud -d postgres < nextcloud.sql
docker compose run --rm -T --no-deps --entrypoint tar app -xz -C /var/www/html < nextcloud-files.tar.gz
docker compose up -d
docker compose exec -u www-data app php occ maintenance:mode --off
```

Ikkinchi buyruq `nextcloud` foydalanuvchisi va bazasi allaqachon borligi haqida ikkita xato chiqaradi. Bu kutilgan holat, qolgani tiklanadi.

### Yangilash

Avval nusxa oling. Keyin 35-versiyaning tuzatishlarini shunday olasiz:

```bash
docker compose pull
docker compose up -d
```

Katta versiyaga o‘tish uchun `compose.yaml` da `35` ni `36` ga almashtirib, shu ikki buyruqni bajarasiz. Faqat bittadan o‘ting: 35 dan birdan 37 ga o‘tib bo‘lmaydi. Bazaning `postgres:18` raqamiga esa tegmang, uni almashtirish alohida ish.

### O‘chirish

`docker compose down` konteynerlarni o‘chiradi, fayllaringiz qoladi. Sinab bo‘lib, hammasini butunlay yo‘q qilmoqchi bo‘lsangiz, `docker compose down -v` yozing: u **fayllarni ham o‘chiradi**.
