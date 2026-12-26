Bu yerda Vaultwarden’ni o‘z kompyuteringizda ishga tushirasiz, keyin xuddi shu fayl bilan serverga qo‘yasiz. Docker o‘rnatilgan bo‘lishi kerak. Docker hali notanish bo‘lsa, avval [Docker kursini](/lessons/docker-from-zero) o‘qing.

### 1. Sozlamalar

`vaultwarden` nomli papka oching va unda `.env` faylini yarating:

```text
ADDRESS=localhost
SIGNUPS=true
```

`ADDRESS` ombor ochiladigan manzil. `SIGNUPS` yangi hisob ochishga ruxsat beradi, uni 5-qadamda yopasiz.

### 2. Compose fayli

Shu papkada `compose.yaml` faylini yarating:

```yaml
services:
  vaultwarden:
    image: vaultwarden/server:1.38.0
    environment:
      DOMAIN: https://${ADDRESS:?}
      SIGNUPS_ALLOWED: ${SIGNUPS:?}
    volumes:
      - vault:/data
    restart: unless-stopped

  caddy:
    image: caddy:2
    command: caddy reverse-proxy --from ${ADDRESS:?} --to vaultwarden:80
    ports:
      - "127.0.0.1:443:443"
    volumes:
      - caddy-data:/data
    restart: unless-stopped

volumes:
  vault:
  caddy-data:
```

`vaultwarden` parollar omborini saqlaydi. `caddy` esa HTTPS’ni ta’minlaydi: usiz Vaultwarden hisob ochishga ruxsat bermaydi, hatto o‘z kompyuteringizda ham. `127.0.0.1` tufayli omborni hozircha faqat shu kompyuterdan ochasiz.

### 3. Ishga tushiring

```bash
docker compose up -d
```

Brauzerda `https://localhost` manzilini oching. Brauzer ulanish xavfsiz emasligi haqida ogohlantiradi, chunki sertifikatni kompyuteringizdagi Caddy o‘zi yasagan. Bu yerda “Advanced” orqali davom etsangiz bo‘ladi. **Boshqa saytda bunday ogohlantirish chiqsa, davom etmang.**

### 4. Hisob oching

1. **Create account** ni bosing, email va ismingizni yozing, **Continue** ni bosing. Bu bosqichda xat kelmaydi, email faqat login bo‘ladi.
2. Asosiy parolni ikki marta yozing. U kamida 12 belgidan iborat bo‘lsin. Bir nechta so‘zdan tuzilgan uzun parolni eslab qolish oson.
3. **Create account** ni bosing. Brauzer kengaytmasi taklif qilinsa, **Add it later**, keyin **Skip to web app** ni tanlang. Tanishtiruv oynasi chiqsa, uni ham **Skip** bilan yoping.

Endi birinchi parolni qo‘shing: **Add**, keyin **Login** ni tanlang va nomini yozing. Parol maydoni yonidagi yasash belgisi (Generate password) yangi kuchli parol taklif qiladi, uni **Use this password** bilan oling. Oxirida **Save** ni bosing.

### 5. Ro‘yxatdan o‘tishni yoping

Hamma o‘z hisobini ochib bo‘lgach, `.env` da `SIGNUPS=false` qilib yozing va qayta ishga tushiring:

```bash
docker compose up -d
```

Hisob ochish tugmasi ko‘rinib turaveradi, lekin begona odam endi ro‘yxatdan o‘ta olmaydi.

### Serverga qo‘yish

Telefoningizdan ham foydalanish uchun Vaultwarden doim yoqiq turadigan serverda, o‘z domeningizda ishlashi kerak. Server va domen qanday tayyorlanishi [oltinchi Docker darsida](/articles/deploy-docker-compose-to-a-server) yozilgan. Serverda xuddi shu ikki faylni yarating va ikki narsani o‘zgartiring:

- `.env` da `ADDRESS` ga domeningizni yozing, masalan `vault.example.com`. `SIGNUPS=true` bo‘lsin.
- `compose.yaml` da `caddy` ning `ports` qismini shunday qiling:

```yaml
    ports:
      - "80:80"
      - "443:443"
```

`docker compose up -d` dan keyin manzilni oching: Caddy haqiqiy sertifikat oladi va ogohlantirish chiqmaydi. Hisobingizni oching va 5-qadamdagidek ro‘yxatdan o‘tishni **darhol yoping**.

Telefon yoki brauzerga Bitwarden’ning rasmiy ilovasini o‘rnating. Kirish oynasida server sifatida **self-hosted** ni tanlab, domeningizni `https://` bilan yozing. Bu qadamlar sinalganda Bitwarden’ning buyruq qatori uchun rasmiy dasturi shu serverga ulanib, parolni o‘qidi. Telefon ilovasi alohida sinalmagan.

### Zaxira nusxa

```bash
docker compose exec vaultwarden /vaultwarden backup
docker compose exec vaultwarden sh -c "tar -cz -f /tmp/vault.tar.gz -C /data --exclude='db.sqlite3*' --exclude=icon_cache . && rm /data/db_*.sqlite3"
docker compose cp vaultwarden:/tmp/vault.tar.gz .
```

Birinchi buyruq ishlab turgan bazadan toza nusxa oladi. Ikkinchisi uni biriktirilgan fayllar bilan bitta arxivga yig‘adi, uchinchisi arxivni papkangizga chiqaradi. `vault.tar.gz`, `.env` va `compose.yaml` ni boshqa kompyuterga yoki diskka ko‘chirib qo‘ying.

Nusxani yangi joyda tiklash uchun uchala faylni bitta papkaga qo‘ying:

```bash
docker compose run --rm -v ./vault.tar.gz:/vault.tar.gz:ro --entrypoint sh vaultwarden -c "tar -xz -f /vault.tar.gz -C /data && mv /data/db_*.sqlite3 /data/db.sqlite3"
docker compose up -d
```

Hisobingizga eski asosiy parol bilan kirasiz. Bu buyruqlar bo‘sh joy uchun: ishlab turgan omborning ustiga tiklamang.

### Yangilash

Parollar turgan dasturni vaqtida yangilab turing. Avval nusxa oling, [chiqqan versiyalar ro‘yxatidan](https://github.com/dani-garcia/vaultwarden/releases) yangi raqamni ko‘ring va `compose.yaml` da `1.38.0` o‘rniga yozing. Keyin:

```bash
docker compose up -d
```

### O‘chirish

`docker compose down` konteynerlarni o‘chiradi, ombor qoladi. `docker compose down -v` esa **hamma parollarni ham o‘chiradi**, uni faqat sinab bo‘lgach ishlating.
