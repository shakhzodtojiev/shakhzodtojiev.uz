O‘tgan darsda tayyor image ishlatdik. Endi o‘zingiznikini yig‘asiz: Python’da yozilgan kichik eslatmalar sayti. Shu loyiha kursning oxirigacha biz bilan bo‘ladi.

Kompyuterga Python o‘rnatish shart emas, u image ichida bo‘ladi. Linux’da `docker` buyruqlarining oldiga `sudo` qo‘shishni unutmang.

## Loyiha

`notes` nomli papka oching va ichida to‘rtta fayl yarating. Birinchisi saytning o‘zi, `app.py`:

```python
from pathlib import Path

from flask import Flask, redirect, render_template_string, request

app = Flask(__name__)
NOTES = Path("data/notes.txt")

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


@app.get("/")
def show():
    notes = NOTES.read_text().splitlines() if NOTES.exists() else []
    return render_template_string(PAGE, notes=notes)


@app.post("/")
def add():
    NOTES.parent.mkdir(exist_ok=True)
    with NOTES.open("a") as file:
        file.write(request.form["note"] + "\n")
    return redirect("/")
```

Kodni to‘liq tushunish shart emas. U sahifani ko‘rsatadi va yozgan eslatmangizni `data/notes.txt` fayliga qo‘shadi.

Ikkinchisi `requirements.txt`, unda kerakli kutubxona yoziladi:

```text
flask==3.1.3
```

## Dockerfile yozing

Uchinchi faylning nomi `Dockerfile`, kengaytmasi yo‘q. Bu image’ni qanday yig‘ish retsepti:

```dockerfile
FROM python:3.14-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["flask", "run", "--host=0.0.0.0", "--port=8000"]
```

Docker uni yuqoridan pastga bajaradi:

| Qator | Nima qiladi |
| --- | --- |
| `FROM` | Python o‘rnatilgan tayyor image’dan boshlaydi |
| `WORKDIR` | image ichida ish papkasini belgilaydi |
| `COPY requirements.txt .` | kutubxonalar ro‘yxatini image’ga ko‘chiradi |
| `RUN` | yig‘ish paytida buyruq bajaradi, bu yerda Flask’ni o‘rnatadi |
| `COPY . .` | qolgan fayllarni ko‘chiradi |
| `CMD` | konteyner ishga tushganda nima bajarilishini aytadi |

Kutubxonalar ro‘yxati nega alohida ko‘chirilganini 5-darsda ko‘ramiz.

## Keraksiz fayllarni qoldiring

To‘rtinchi fayl `.dockerignore`. Unda yozilganlar image’ga tushmaydi:

```text
.git
.venv
.env
__pycache__
data
```

Eng muhimi `.env`: parollar odatda shu faylda turadi. Image’ni olgan odam uning ichidagi hamma faylni ocha oladi.

## Yig‘ing

Terminalda `notes` papkasiga kiring va yig‘ing:

```bash
docker build -t notes .
```

`-t notes` image’ga nom beradi. Oxiridagi nuqta “fayllarni shu papkadan ol” degani, uni tushirib qoldirmang.

Tayyor image ro‘yxatda ko‘rinadi:

```bash
docker image ls notes
```

## Ishga tushiring

```bash
docker run -d --name notes -p 8000:8000 notes
```

Bu yerda birinchi `notes` konteynerning, oxirgisi image’ning nomi. Brauzerda `http://localhost:8000` manzilini oching va bir nechta eslatma yozing.

Ochilmasa, `docker logs notes` ga qarang. U yerda Flask’ning “development server” haqidagi ogohlantirishi ham bor. O‘rganish uchun bu yetadi, haqiqiy serverga mosini 5-darsda qo‘yamiz.

## Kodni o‘zgartiring

`app.py` ichida `<h1>Eslatmalar</h1>` ni `<h1>Mening eslatmalarim</h1>` ga almashtiring va sahifani yangilang. Hech narsa o‘zgarmadi: image ichida kodning eski nusxasi turibdi.

Image’ni qaytadan yig‘ing, eski konteynerni o‘chiring va yangisini oching:

```bash
docker build -t notes .
docker rm -f notes
docker run -d --name notes -p 8000:8000 notes
```

Endi yangi sarlavha chiqadi. Yig‘ish bu safar tezroq tugaydi, chunki Docker o‘zgarmagan qadamlarni eslab qolgan.

Lekin eslatmalaringiz yo‘qoldi: ular eski konteyner ichida edi. Buni keyingi darsda tuzatamiz.

## Ko‘p uchraydigan ikki xato

- **Konteyner ishlayapti, sahifa esa ochilmaydi.** `CMD` qatorida `--host=0.0.0.0` borligini tekshiring. Usiz Flask faqat konteynerning o‘zidan kelgan so‘rovlarga javob beradi.
- **`failed to read dockerfile`**: siz boshqa papkadasiz yoki faylning nomi boshqacha. Nomi aynan `Dockerfile` bo‘lsin, `Dockerfile.txt` emas.

## Esda qolsin

- `Dockerfile` retsept, `docker build` shu retsept bo‘yicha image yig‘adi.
- `RUN` yig‘ish paytida, `CMD` konteyner ishga tushganda bajariladi.
- Kod o‘zgarsa, image’ni qayta yig‘ib, yangi konteyner ochasiz.

Keyingi darsda eslatmalar konteyner o‘chganda ham saqlanib qoladigan bo‘ladi.
