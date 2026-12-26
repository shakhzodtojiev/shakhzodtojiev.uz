Oldingi darsda yangi konteyner ochganingizda eslatmalar yo‘qolgan edi. Bu darsda ularni konteynerdan tashqarida saqlaysiz: konteynerni o‘chirsangiz ham, ular joyida qoladi.

Sizga 2-darsdagi `notes` papkasi va shu nomli image kerak. Image o‘chib ketgan bo‘lsa, papkada `docker build -t notes .` buyrug‘ini bering.

## Fayllar qayerda turadi

Har bir konteynerning o‘z fayl tizimi bor. Sayt `/app/data/notes.txt` fayliga yozadi, bu fayl esa shu konteynerning ichida. `docker stop` unga tegmaydi, `docker rm` konteyner bilan birga uni ham o‘chiradi.

Yangi kod uchun esa konteynerni har safar almashtirasiz. Demak, ma’lumot boshqa joyda turishi kerak. Docker’da bunday joy **volume** deyiladi: uni Docker o‘zi yaratadi va konteynerlardan alohida saqlaydi.

## Volume ulang

Eski konteynerni o‘chirib, yangisini volume bilan oching:

```bash
docker rm -f notes
docker run -d --name notes -p 8000:8000 -v notes-data:/app/data notes
```

Yangi qismi `-v notes-data:/app/data`. Chapda volume’ning nomi, o‘ngda u konteyner ichida qaysi papka bo‘lib ko‘rinishi. `notes-data` hali yo‘q edi, Docker uni o‘zi yaratdi.

`http://localhost:8000` manzilini ochib, bir nechta eslatma yozing. Keyin konteynerni o‘chiring va qaytadan oching:

```bash
docker rm -f notes
docker run -d --name notes -p 8000:8000 -v notes-data:/app/data notes
```

Sahifani yangilang: eslatmalar joyida. Konteyner yangi, papka esa o‘sha.

## Volume’larni ko‘ring

```bash
docker volume ls
docker volume inspect notes-data
```

Birinchisi hamma volume’larni sanaydi. Ikkinchisi bittasi haqida batafsil aytadi, masalan qachon yaratilgani va diskda qayerda turgani.

## Kod yozayotganda: o‘z papkangizni ulang

2-darsda har bir o‘zgarish uchun image’ni qayta yig‘dik. Kod yozayotganda bu sekin. `-v` ning chap tomoniga volume nomi o‘rniga kompyuterdagi papkani yozsa ham bo‘ladi. Bu **bind mount** deyiladi.

`notes` papkasida turib bajaring, Windows’da PowerShell’dan foydalaning:

```bash
docker rm -f notes
docker run --rm -it --name notes -p 8000:8000 -v "$(pwd)":/app -v notes-data:/app/data notes flask run --host=0.0.0.0 --port=8000 --debug
```

Bu safar uchta yangilik bor:

- `-v "$(pwd)":/app` siz turgan papkani konteynerga ulaydi. Sayt endi image’dagi nusxani emas, kompyuteringizdagi `app.py` ni ishlatadi.
- Image nomidan keyin yozilgan buyruq `CMD` ning o‘rniga bajariladi. `--debug` tufayli Flask kod o‘zgarganini sezib, o‘zi qayta ishga tushadi.
- `--rm` to‘xtagan konteynerni o‘zi o‘chiradi, `-it` esa uni terminalga bog‘laydi.

`app.py` da sarlavhani o‘zgartirib saqlang va sahifani yangilang. O‘zgarish darhol ko‘rinadi, hech narsani yig‘ish shart emas. To‘xtatish uchun `Ctrl+C` bosing.

`--debug` faqat o‘z kompyuteringiz uchun. Uni serverda yoqmang: xato chiqqanda u begona odamga kodingizni ko‘rsatadi.

## Qaysi birini tanlash kerak

| | Volume | Bind mount |
| --- | --- | --- |
| Chap tomonda | nom: `notes-data` | papka: `"$(pwd)"` |
| Qayerda turadi | Docker boshqaradigan joyda | siz ko‘rsatgan papkada |
| Nimaga yaraydi | baza, yuklangan fayllar | kod yozish, sozlama fayli berish |

## Volume’ni o‘chiring

Volume konteyner bilan birga o‘chmaydi, uni alohida o‘chirasiz. Bu buyruqdan keyin eslatmalar qaytmaydi:

```bash
docker volume rm notes-data
```

Keyingi darsda eslatmalar faylda emas, PostgreSQL bazasida turadi, shuning uchun bu volume endi kerak bo‘lmaydi.

## Ko‘p uchraydigan ikki xato

- **Volume ulangan, ma’lumot esa yo‘q.** Nomda xato bo‘lishi mumkin: `-v note-data:/app/data` deb yozsangiz, Docker ogohlantirmaydi, yangi bo‘sh volume yaratadi. `docker volume ls` ga qarang.
- **`volume is in use`**: volume’ni biror konteyner ushlab turibdi, u to‘xtagan bo‘lishi ham mumkin. `docker ps -a` bilan toping va avval o‘sha konteynerni o‘chiring.

## Esda qolsin

- Konteynerni istalgan payt o‘chirsa bo‘ladigan qilib ishlating, kerakli ma’lumot volume’da tursin.
- `docker rm` volume’ga tegmaydi, `docker volume rm` esa ma’lumotni butunlay o‘chiradi.
- Kod yozayotganda bind mount, ma’lumot uchun volume.

Keyingi darsda saytning yoniga PostgreSQL qo‘shasiz va ikkalasini bitta buyruq bilan ishga tushirasiz.
