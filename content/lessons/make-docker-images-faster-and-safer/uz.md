Image’ingiz ishlayapti, lekin uni haqiqiy serverga qo‘yishga hali erta: ichida o‘rganish uchun mo‘ljallangan server bor va hamma narsa `root` nomidan ishlaydi. Bu darsda shularni tuzatasiz va image nega ba’zan sekin, ba’zan bir zumda yig‘ilishini bilib olasiz.

Sizga 4-darsdagi `notes` papkasi kerak.

## Qatlamlar va kesh

Dockerfile’dagi har bir qadam bitta **qatlam** qoldiradi, image shu qatlamlardan yig‘iladi. Docker tayyor qatlamlarni saqlab qo‘yadi. Qayta yig‘ganingizda qadam o‘zgarmagan bo‘lsa, tayyorini oladi. Bu **kesh** deyiladi.

Ko‘rib qo‘ying. Avval yig‘ing, keyin `app.py` dagi sarlavhani o‘zgartiring va yana yig‘ing:

```bash
docker compose build
```

Ikkinchi safar kutubxonalarni o‘rnatish qadami yonida `CACHED` yozuvi turadi: u qaytadan bajarilmadi.

Bir qadam o‘zgarsa, undan keyingi hamma qadamlar ham qaytadan bajariladi. 2-darsda `requirements.txt` ni alohida ko‘chirganimizning sababi shu:

```dockerfile
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
```

Agar birinchi qatorda `COPY . .` turganida, bitta harfni o‘zgartirsangiz ham hamma kutubxonalar boshidan o‘rnatilardi. Qoida oddiy: kam o‘zgaradigan narsa yuqorida, ko‘p o‘zgaradigani pastda.

## Haqiqiy server qo‘ying

`flask run` faqat o‘rganish va kod yozish uchun. Haqiqiy serverda uning o‘rniga **gunicorn** ishlatamiz. U `requirements.txt` ga qo‘shiladi:

```text
flask==3.1.3
psycopg[binary]==3.3.11
gunicorn==27.0.1
```

## Yangi Dockerfile

`Dockerfile` ni butunlay shunga almashtiring:

```dockerfile
FROM python:3.14 AS build
RUN python -m venv /venv
COPY requirements.txt .
RUN /venv/bin/pip install --no-cache-dir -r requirements.txt

FROM python:3.14-slim
WORKDIR /app
RUN useradd --create-home app
ENV PATH="/venv/bin:$PATH"
COPY --from=build /venv /venv
COPY . .
USER app
CMD ["gunicorn", "--bind=0.0.0.0:8000", "--threads=4", "app:app"]
```

**Ikki bosqich.** Faylda ikkita `FROM` bor. Birinchi bosqich to‘liq `python:3.14` image’ida kutubxonalarni `/venv` papkasiga o‘rnatadi. Unda kompilyator va boshqa asboblar bor, ba’zi kutubxonalar ularsiz o‘rnatilmaydi. Ikkinchi bosqich kichik `slim` image’dan boshlanadi va birinchisidan faqat `/venv` ni oladi. Tayyor image ikkinchi bosqichdan chiqadi, asboblar esa unga tushmaydi.

**Oddiy foydalanuvchi.** `useradd` `app` nomli foydalanuvchi yaratadi, `USER app` dan keyingi hamma narsa uning nomidan ishlaydi. Saytda teshik topilsa, buzib kirgan odam `root` bo‘lib qolmaydi va image’dagi fayllarni o‘zgartira olmaydi.

**`app:app`** degani: `app.py` faylidagi `app` o‘zgaruvchisi. `--threads=4` bo‘lgani uchun sayt bir vaqtda to‘rtta so‘rovga javob bera oladi.

## Ishga tushiring

```bash
docker compose up -d --build
docker compose exec web id
docker compose logs web
```

`id` buyrug‘ining javobida `root` emas, `app` turibdi. Log’da “development server” ogohlantirishi ham yo‘qoldi.

Ikki bosqich hajmga qanday ta’sir qilganini ham ko‘ring. `--target build` faqat birinchi bosqichni yig‘adi:

```bash
docker build --target build -t notes-build .
docker image ls "notes-*"
```

Asboblari bor `notes-build` bir gigabaytdan katta, saytingiz ishlaydigan `notes-web` esa undan bir necha barobar kichik. `notes-build` endi kerak emas, uni `docker rmi notes-build` bilan o‘chirsa bo‘ladi.

## Yig‘ish paytida parol kerak bo‘lsa

Ba’zi kutubxonalar yopiq serverda turadi va `pip install` parol so‘raydi. Uni `ENV`, `ARG` yoki `COPY` bilan bermang: u image ichida qoladi va image’ni olgan odam uni topa oladi.

Buning uchun **build secret** bor. Fayl faqat bitta qadam davomida ko‘rinadi va hech qaysi qatlamga yozilmaydi. Masalan, `pip` parolni `.netrc` faylidan o‘qiy oladi:

```dockerfile
RUN --mount=type=secret,id=netrc,target=/root/.netrc \
    /venv/bin/pip install --no-cache-dir -r requirements.txt
```

Faylning o‘zini yig‘ish paytida berasiz:

```bash
docker build --secret id=netrc,src=$HOME/.netrc -t notes .
```

Bizning loyihamizga bu kerak emas, shuning uchun Dockerfile’ni shundayligicha qoldiring.

## Ko‘p uchraydigan ikki xato

- **`Permission denied`**: dastur `app` nomidan ishlayapti, papka esa `root` niki. Dastur yozadigan papka bo‘lsa, `USER app` dan oldin egasini almashtiring: `RUN mkdir data && chown app data`. Bizda ma’lumot bazada turadi, shuning uchun bu kerak bo‘lmadi.
- **Har safar hammasi boshidan o‘rnatiladi**: `COPY . .` kutubxonalarni o‘rnatishdan oldin turibdi. Uni pastga tushiring.

## Esda qolsin

- Kam o‘zgaradigan qadamlar yuqorida, kod pastda.
- Yig‘ish asboblari birinchi bosqichda qoladi, tayyor image’ga faqat keraklisi o‘tadi.
- Dastur `root` nomidan ishlamasin, parollar image’ga tushmasin.

Keyingi, oxirgi darsda shu loyihani serverga chiqarasiz.
