Shu paytgacha bitta konteyner bilan ishladik. Haqiqiy loyihada esa ular ko‘proq: sayt, baza, ba’zan yana bir nechtasi. Bu darsda eslatmalarni PostgreSQL bazasiga ko‘chirasiz va ikkala konteynerni bitta buyruq bilan ishga tushirasiz.

**Compose** shuning uchun kerak: konteynerlaringizni bitta faylda yozib qo‘yasiz, uzun `docker run` buyruqlarini eslab yurmaysiz. U Docker Desktop bilan ham, 1-darsdagi Linux buyrug‘i bilan ham birga o‘rnatiladi. Tekshirib ko‘ring:

```bash
docker compose version
```

Oldingi darsdagi konteyner 8000-portni band qilib turmasligi uchun uni o‘chiring:

```bash
docker rm -f notes
```

## Saytni bazaga ulang

`notes` papkasidagi `app.py` ni shunga almashtiring:

```python
import psycopg
from flask import Flask, redirect, render_template_string, request

app = Flask(__name__)

PAGE = """
<!doctype html>
<title>Eslatmalar</title>
<h1>Eslatmalar</h1>
<form method="post">
  <input name="note" required autofocus>
  <button>Qo‘shish</button>
</form>
<ul>{% for note in notes %}<li>{{ note }}</li>{% endfor %}</ul>
"""

with psycopg.connect() as db:
    db.execute("CREATE TABLE IF NOT EXISTS notes (id serial PRIMARY KEY, body text NOT NULL)")


@app.get("/")
def show():
    with psycopg.connect() as db:
        notes = [body for (body,) in db.execute("SELECT body FROM notes ORDER BY id")]
    return render_template_string(PAGE, notes=notes)


@app.post("/")
def add():
    with psycopg.connect() as db:
        db.execute("INSERT INTO notes (body) VALUES (%s)", [request.form["note"]])
    return redirect("/")
```

Sayt ishga tushganda jadvalni yaratadi, keyin eslatmalarni undan o‘qiydi va unga yozadi. Kodda bazaning manzili ham, paroli ham yo‘q: `psycopg.connect()` ularni muhit o‘zgaruvchilaridan oladi, biz ularni hozir Compose faylida beramiz.

`requirements.txt` ga bazaga ulanadigan kutubxonani qo‘shing:

```text
flask==3.1.3
psycopg[binary]==3.3.11
```

`Dockerfile` o‘zgarmaydi.

## Parolni alohida saqlang

Shu papkada `.env` faylini yarating va parolni o‘zingiz o‘ylab toping. Unda faqat lotin harflari va raqamlar bo‘lsin:

```text
POSTGRES_PASSWORD=ozingizningparolingiz
```

Bu fayl 2-darsda `.dockerignore` ga yozilgan, shuning uchun image’ga tushmaydi. Loyihani Git’da saqlasangiz, uni `.gitignore` ga ham qo‘shing.

## Compose faylini yozing

Fayl nomi `compose.yaml`:

```yaml
services:
  web:
    build: .
    ports:
      - "8000:8000"
    environment:
      PGHOST: db
      PGUSER: postgres
      PGPASSWORD: ${POSTGRES_PASSWORD:?}
    depends_on:
      db:
        condition: service_healthy

  db:
    image: postgres:18
    environment:
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?}
    volumes:
      - db-data:/var/lib/postgresql
    healthcheck:
      test: pg_isready -h 127.0.0.1 -U postgres
      interval: 2s
      timeout: 3s
      retries: 30

volumes:
  db-data:
```

`services` ostida ikkita servis bor: `web` va `db`. Har biri alohida konteyner bo‘ladi. Ko‘p qatorlar sizga tanish, faqat ular endi buyruqda emas, faylda:

| Faylda | `docker run` da |
| --- | --- |
| `build: .` | oldindan `docker build` |
| `ports` | `-p` |
| `environment` | `-e` |
| `volumes` | `-v` |

Uchta yangi narsa esa Compose’ni foydali qiladi.

**Servis nomi manzil bo‘ladi.** `PGHOST: db` qatoriga qarang. Compose servislarni bitta tarmoqqa qo‘yadi, u yerda ular bir-birini nomi bilan topadi. `db` da `ports` yo‘q, shuning uchun baza tashqariga ochilmaydi, `web` esa unga bemalol ulanadi.

**`healthcheck` va `depends_on`.** Baza ishga tushganidan keyin ham bir necha soniya tayyorlanadi. `healthcheck` har ikki soniyada “tayyormisan?” deb so‘raydi, `condition: service_healthy` esa `web` ni javob “ha” bo‘lguncha kuttiradi.

**`${POSTGRES_PASSWORD:?}`.** Compose qiymatni `.env` dan oladi. `:?` borligi uchun parol yozilmagan bo‘lsa, u ishga tushmaydi va xato beradi.

## Ishga tushiring

```bash
docker compose up -d --build
```

Compose Postgres’ni yuklab oladi, saytni yig‘adi, tarmoq va volume yaratadi, bazani kutadi va saytni ochadi. `http://localhost:8000` manzilida bir nechta eslatma yozing.

Nima bo‘layotganini shunday ko‘rasiz:

```bash
docker compose ps
docker compose logs web
```

Bazaning ichiga ham qarab ko‘ring:

```bash
docker compose exec db psql -U postgres -c "SELECT * FROM notes"
```

## O‘chiring va qayta yoqing

```bash
docker compose down
docker compose up -d
```

`down` konteynerlar va tarmoqni o‘chiradi, volume esa qoladi. Shuning uchun eslatmalar joyida.

Hammasini ma’lumot bilan birga o‘chirish kerak bo‘lsa, `-v` qo‘shiladi: `docker compose down -v`. Uni o‘ylab ishlating, eslatmalar qaytmaydi.

## Ko‘p uchraydigan ikki xato

- **`password authentication failed`**: `.env` dagi parolni keyin o‘zgartirgansiz. Postgres uni faqat birinchi ishga tushganda, volume hali bo‘sh bo‘lganda o‘qiydi. Eski parolni qaytaring. Ma’lumot kerak bo‘lmasa, `docker compose down -v` dan keyin qaytadan boshlasa ham bo‘ladi.
- **`Connection refused` va manzilda `localhost`**: konteyner ichida `localhost` konteynerning o‘zi, kompyuteringiz ham, baza ham emas. `PGHOST` da servis nomi, ya’ni `db` tursin.

## Esda qolsin

- `compose.yaml` da butun loyiha yoziladi, `docker compose up -d` uni ishga tushiradi.
- Servislar bir-birini nomi bilan topadi. Bazaning portini tashqariga ochish shart emas.
- `down` ma’lumotga tegmaydi, `down -v` uni o‘chiradi.

Keyingi darsda image’ni haqiqiy serverga tayyorlaysiz: u tezroq yig‘iladi va xavfsizroq bo‘ladi.
