Loyiha kompyuteringizda ishlayapti. Bu oxirgi darsda uni serverga qo‘yasiz, HTTPS bilan ochasiz, yangilashni va zaxira nusxa olishni o‘rganasiz.

Kerak bo‘ladi:

- 5-darsdagi `notes` papkasi;
- internetdagi Linux server, unga `ssh` orqali kirish va [rasmiy qo‘llanma](https://docs.docker.com/engine/install/) bo‘yicha o‘rnatilgan Docker;
- shu serverga yo‘naltirilgan domen, masalan `notes.example.com`;
- [Docker Hub](https://hub.docker.com/) hisobi, u bepul.

Serverda boshqa sayt ishlab turgan bo‘lsa, bu mashq uchun boshqasini oling: 80- va 443-portlar bo‘sh bo‘lishi kerak.

Quyidagi buyruqlarda `ismingiz` o‘rniga Docker Hub’dagi nomingizni, `user@server` o‘rniga serveringizni, `notes.example.com` o‘rniga domeningizni yozing.

## Image’ni registry’ga yuboring

Server image’ni o‘zi yig‘masin: buning uchun unga kodingiz kerak bo‘ladi va yig‘ish xotirani band qiladi. Image’ni bir marta yig‘ib, **registry** ga, ya’ni image’lar omboriga qo‘yamiz, server uni o‘sha yerdan oladi. Eng mashhuri Docker Hub, `nginx` va `postgres` ham shu yerdan kelgan.

`notes` papkasida bajaring:

```bash
docker login
docker build --platform linux/amd64 -t ismingiz/notes:1.0 .
docker push ismingiz/notes:1.0
```

- `ismingiz/notes` image qayerga borishini, `1.0` esa versiyasini bildiradi. Har yangilashda yangi raqam bering, shunda eskisiga qaytish oson bo‘ladi.
- `--platform linux/amd64` ko‘pchilik serverlarga mos image yig‘adi. Yangi Mac’larning protsessori boshqacha, shuning uchun busiz yig‘ilgan image serverda ishlamasligi mumkin. Serveringiz ARM bo‘lsa, `linux/arm64` deb yozing.

Docker Hub’ga yuborilgan image odatda hammaga ochiq bo‘ladi, kodingizni istagan odam yuklab ola oladi. Yopiq kerak bo‘lsa, avval saytda `notes` nomli yopiq repozitoriy oching, bepul hisobda bittasiga ruxsat bor. Shunda serverda ham bir marta `docker login` qilasiz.

## Server uchun Compose fayli

Kompyuteringizda `compose.server.yaml` faylini yarating:

```yaml
services:
  web:
    image: ismingiz/notes:1.0
    restart: unless-stopped
    environment:
      PGHOST: db
      PGUSER: postgres
      PGPASSWORD: ${POSTGRES_PASSWORD:?}
    depends_on:
      db:
        condition: service_healthy

  db:
    image: postgres:18
    restart: unless-stopped
    environment:
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?}
    volumes:
      - db-data:/var/lib/postgresql
    healthcheck:
      test: pg_isready -h 127.0.0.1 -U postgres
      interval: 2s
      timeout: 3s
      retries: 30

  caddy:
    image: caddy:2
    restart: unless-stopped
    command: caddy reverse-proxy --from notes.example.com --to web:8000
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - caddy-data:/data

volumes:
  db-data:
  caddy-data:
```

4-darsdagi fayldan to‘rtta farqi bor:

- `build: .` o‘rniga `image`: server tayyor image’ni oladi.
- `restart: unless-stopped`: dastur yiqilsa yoki server qayta yonsa, Docker konteynerni o‘zi yoqadi.
- `web` da `ports` yo‘q: unga tashqaridan emas, `caddy` orqali kiriladi.
- `caddy` degan veb-server qo‘shildi. U HTTPS sertifikatini o‘zi oladi, o‘zi yangilaydi va so‘rovlarni `web` ga uzatadi.

Serverda `ufw` ishlatsangiz, bilib qo‘ying: Docker `ports` da ochgan portlarga `ufw` qoidalari ta’sir qilmaydi. Shuning uchun `ports` ga faqat hammaga ochiq bo‘lishi kerak narsani yozing.

## Serverda ishga tushiring

Avval kompyuteringizdan faylni serverga yuboring:

```bash
ssh user@server mkdir -p notes
scp compose.server.yaml user@server:notes/compose.yaml
```

Keyin serverga kiring:

```bash
ssh user@server
```

Serverda `notes` papkasiga o‘ting, tasodifiy parol yarating va hammasini yoqing. `docker` buyruqlari oldiga `sudo` kerak bo‘lishi mumkin:

```bash
cd notes
(umask 077 && echo "POSTGRES_PASSWORD=$(openssl rand -hex 24)" > .env)
docker compose up -d
docker compose ps
```

`umask 077` tufayli `.env` faylini faqat siz o‘qiy olasiz.

Bir daqiqadan keyin brauzerda `https://notes.example.com` manzilini oching. Ochilmasa, `docker compose logs caddy` ga qarang.

Bu saytda parol yo‘q: manzilni bilgan har kim eslatmalarni o‘qiydi va yozadi. Shaxsiy narsa yozmang, mashq tugagach saytni `docker compose down` bilan o‘chirib qo‘ying.

## Yangilang

Kodni o‘zgartirdingiz. Kompyuteringizda yangi versiyani yig‘ib yuboring:

```bash
docker build --platform linux/amd64 -t ismingiz/notes:1.1 .
docker push ismingiz/notes:1.1
```

`compose.server.yaml` da `1.0` ni `1.1` ga almashtiring, faylni yana serverga yuboring va serverda bajaring:

```bash
docker compose pull web
docker compose up -d
```

Compose faqat o‘zgargan konteynerni almashtiradi, baza ishlab turaveradi. Yangi versiyada xato chiqsa, raqamni `1.0` ga qaytarib, yana `docker compose up -d` qiling.

## Zaxira nusxa oling

Volume zaxira nusxa emas: server diski buzilsa, u ham ketadi. Bazaning nusxasini serverda shunday olasiz:

```bash
docker compose exec -T db pg_dump -U postgres -Fc postgres > notes.dump
```

Uni kompyuteringizga ko‘chirib oling:

```bash
scp user@server:notes/notes.dump .
```

Nusxadan tiklash buyrug‘i esa bu. U jadvallarni nusxadagi holatiga qaytaradi, nusxadan keyin yozilganlar o‘chib ketadi:

```bash
docker compose exec -T db pg_restore -U postgres -d postgres --clean --if-exists < notes.dump
```

Tiklashni bir marta sinab ko‘ring. Sinalmagan nusxaga ishonib bo‘lmaydi.

## Ko‘p uchraydigan ikki xato

- **`exec format error`** yoki **`no matching manifest`**: image boshqa protsessor uchun yig‘ilgan. `--platform` bilan qaytadan yig‘ing.
- **Sayt HTTPS bilan ochilmaydi**: domen hali serverga yo‘naltirilmagan yoki 80- va 443-portlar provayder sozlamalarida yopiq. Sertifikat olish uchun ikkalasi ham kerak.

## Esda qolsin

- Image’ni bir joyda yig‘asiz, registry’ga qo‘yasiz, server uni tayyor holda oladi.
- Har versiyaga alohida raqam bering, qaytish oson bo‘ladi.
- Bazadan muntazam nusxa oling va uni boshqa joyda saqlang.

Tabriklayman, siz kichik saytni noldan serverga chiqardingiz. Endi bilganingizni kursning yakuniy testida sinab ko‘ring.
