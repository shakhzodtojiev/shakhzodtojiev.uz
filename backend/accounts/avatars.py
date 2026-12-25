"""Pictures uploaded by members are untrusted, so size and type are checked before opening them."""

import fcntl
from contextlib import contextmanager
from io import BytesIO

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from PIL import Image, ImageOps

SIDE = 512
MAX_BYTES = 5 * 1024 * 1024
FORMATS = ["JPEG", "PNG", "WEBP"]
# A small file can take hundreds of megabytes in memory. A plain JPEG is opened scaled down, so it may be larger.
# MPO: some phones put a second picture inside the JPEG.
MAX_PIXELS = {"JPEG": 120_000_000, "MPO": 120_000_000}
MAX_PIXELS_IN_MEMORY = 8_000_000
MAX_PIXELS_PROGRESSIVE = 24_000_000


def limit(image):
    if image.info.get("progressive"):
        return MAX_PIXELS_PROGRESSIVE
    return MAX_PIXELS.get(image.format, MAX_PIXELS_IN_MEMORY)


@contextmanager
def one_at_a_time():
    """Keeps two processes from opening large pictures at once and filling the container's memory."""
    with open("/tmp/avatar.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def square(file):
    """Crops the picture to a square and returns a WebP without hidden metadata."""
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
