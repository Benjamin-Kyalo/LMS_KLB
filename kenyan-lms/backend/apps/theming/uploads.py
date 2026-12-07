"""Validation for administrator-uploaded public-site images.

The browser's content type is only a hint. A file is accepted when its name,
bytes and decoded image all agree, so a renamed script cannot become a hero
photo.
"""
import os

from PIL import Image, UnidentifiedImageError
from rest_framework.exceptions import ValidationError

HERO_IMAGE_MAX_BYTES = 5 * 1024 * 1024
HERO_IMAGE_MIN_SIZE = (640, 360)
BRAND_LOGO_MIN_SIZE = (64, 64)
HERO_IMAGE_FORMATS = {
    "JPEG": {".jpg", ".jpeg"},
    "PNG": {".png"},
    "WEBP": {".webp"},
}
HERO_IMAGE_CONTENT_TYPES = {
    "image/jpeg", "image/png", "image/webp",
}


def validate_hero_image(
    upload, min_size=HERO_IMAGE_MIN_SIZE, noun="photo",
):
    """Return a safe extension after checking size, bytes and dimensions.

    Photo slots keep the original 640×360 minimum. The platform logo uses a
    smaller minimum because a brand mark is often a compact raster image; all
    files still have to be a real JPG, PNG or WebP with matching bytes.
    """
    if upload is None:
        raise ValidationError({"image": f"Choose a {noun} to upload."})
    if upload.size > HERO_IMAGE_MAX_BYTES:
        raise ValidationError({"image": f"The {noun} must be 5 MB or smaller."})

    extension = os.path.splitext(upload.name or "")[1].lower()
    if extension not in {ext for options in HERO_IMAGE_FORMATS.values() for ext in options}:
        raise ValidationError({"image": f"Use a JPG, PNG or WebP {noun}."})

    content_type = getattr(upload, "content_type", "")
    if content_type and content_type not in HERO_IMAGE_CONTENT_TYPES:
        raise ValidationError({"image": f"Use a JPG, PNG or WebP {noun}."})

    try:
        upload.seek(0)
        with Image.open(upload) as image:
            image_format = image.format
            width, height = image.size
            image.verify()
    except (
        Image.DecompressionBombError, UnidentifiedImageError, OSError,
        SyntaxError, ValueError,
    ):
        raise ValidationError({"image": "The file is not a readable image."}) from None
    finally:
        try:
            upload.seek(0)
        except (AttributeError, OSError, ValueError):
            pass

    if image_format not in HERO_IMAGE_FORMATS or extension not in HERO_IMAGE_FORMATS[image_format]:
        raise ValidationError({"image": f"The {noun} bytes do not match its file name."})
    if width < min_size[0] or height < min_size[1]:
        raise ValidationError({
            "image": f"Use a {noun} at least {min_size[0]}×{min_size[1]} pixels.",
        })
    return extension


# Public name for the shared validator; the old name remains for callers and
# tests that predate the managed photo slots.
validate_site_image = validate_hero_image
