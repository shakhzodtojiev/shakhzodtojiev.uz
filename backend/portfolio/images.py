"""Prepares an uploaded picture: scales it down, converts it to WebP and strips metadata such as location."""

from io import BytesIO
from uuid import uuid4

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from PIL import Image as Pillow
from PIL import ImageOps

MAX_SIDE = 1600
MAX_BYTES = 10 * 1024 * 1024


def check_size(file):
    if file.size > MAX_BYTES:
        raise ValidationError("Rasm 10 MB dan katta bo'lmasin.")


def upload_to(instance, filename):
    """Every picture gets a new name, so browsers can cache it safely."""
    return f"{uuid4().hex}.{filename.rsplit('.', 1)[-1].lower()}"


def prepare(field_file):
    """Touches only a newly uploaded file and returns its size."""
    if field_file._committed:
        return None
    image = Pillow.open(field_file)
    if getattr(image, "is_animated", False):
        return image.size
    image = ImageOps.exif_transpose(image)
    image.thumbnail((MAX_SIDE, MAX_SIDE))
    if image.mode not in ("RGB", "RGBA"):
        image = image.convert("RGBA" if "transparency" in image.info else "RGB")
    out = BytesIO()
    image.save(out, "WEBP", quality=84)
    field_file.save("rasm.webp", ContentFile(out.getvalue()), save=False)
    return image.size
