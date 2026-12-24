"""Foydalanuvchi yuklagan rasm: begona fayl, shuning uchun ochishdan oldin hajmi va turi tekshiriladi."""

import fcntl
from contextlib import contextmanager
from io import BytesIO

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from PIL import Image, ImageOps

SIDE = 512
MAX_BYTES = 5 * 1024 * 1024
FORMATS = ["JPEG", "PNG", "WEBP"]
# Kichkina fayl xotirada yuzlab megabayt joy olishi mumkin. Oddiy JPEG kichraytirib ochiladi, unga ko'proq ruxsat.
# MPO: ba'zi telefonlar JPEG ichiga ikkinchi rasmni ham qo'shadi.
MAX_PIXELS = {"JPEG": 120_000_000, "MPO": 120_000_000}
MAX_PIXELS_IN_MEMORY = 8_000_000
MAX_PIXELS_PROGRESSIVE = 24_000_000


def limit(image):
    if image.info.get("progressive"):
        return MAX_PIXELS_PROGRESSIVE
    return MAX_PIXELS.get(image.format, MAX_PIXELS_IN_MEMORY)


@contextmanager
def one_at_a_time():
    """Ikki jarayon bir vaqtda katta rasm ochib, konteyner xotirasini to'ldirib qo'ymaydi."""
    with open("/tmp/avatar.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def square(file):
    """Rasmni kvadrat qilib kesadi va yashirin ma'lumotlarsiz WebP qaytaradi."""
    if file.size > MAX_BYTES:
        raise ValidationError("Rasm 5 MB dan katta bo'lmasin.", "too_large")
    try:
        file.seek(0)
        image = Image.open(file, formats=FORMATS)
        if image.width * image.height > limit(image):
            raise ValidationError("Rasm o'lchami juda katta.", "too_large")
        with one_at_a_time():
            image.draft("RGB", (SIDE * 2, SIDE * 2))
            image = ImageOps.exif_transpose(image)
            image = ImageOps.fit(image.convert("RGBA" if image.has_transparency_data else "RGB"), (SIDE, SIDE))
    except ValidationError:
        raise
    except Exception as error:
        raise ValidationError("Bu faylni rasm sifatida ochib bo'lmadi.", "invalid") from error
    out = BytesIO()
    image.save(out, "WEBP", quality=84)
    return ContentFile(out.getvalue())
