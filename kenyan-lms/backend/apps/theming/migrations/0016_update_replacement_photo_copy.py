# Update saved public copy for the replacement professional photographs. The
# image paths are unchanged; only inaccurate image descriptions and the photo
# credit need to follow the new locally hosted Pexels images. Admin edits are
# respected: a value is changed only when it still matches the shipped old copy.
from copy import deepcopy

from django.db import migrations

BACKUP_KEY = "public_before_replacement_photo_copy"

REPLACEMENTS = {
    "Unsplash": "Pexels",
    "https://unsplash.com/license": "https://www.pexels.com/license/",
    "Students and teachers in a school learning space": "Illustrative photo of a teacher helping learners in a classroom",
    "Learner practising a school skill": "Illustrative photo of a teacher supporting a learner using a laptop",
    "Education and school records in use": "Illustrative photo of students working with laptops in a classroom",
    "Library shelves holding reference books": "Illustrative photo of students studying with laptops and books in a library",
    "A learner celebrating academic progress": "Illustrative photo of students celebrating success with a high five",
    "Students studying together with books and notebooks": "Illustrative photo of students studying together",
    "A learner thinking through a problem": "Illustrative photo of a person helping a learner with homework on a laptop",
}
REVERSE = {new: old for old, new in REPLACEMENTS.items()}


def replace_copy(value, mapping):
    """Return a copy with exact managed string values replaced."""
    if isinstance(value, dict):
        return {key: replace_copy(child, mapping) for key, child in value.items()}
    if isinstance(value, list):
        return [replace_copy(child, mapping) for child in value]
    if isinstance(value, str):
        return mapping.get(value, value)
    return value


def update_replacement_photo_copy(apps, schema_editor):
    SiteContent = apps.get_model("theming", "SiteContent")
    for record in SiteContent.objects.filter(key="public"):
        original = deepcopy(record.content or {})
        SiteContent.objects.get_or_create(
            key=BACKUP_KEY, defaults={"content": original},
        )
        updated = replace_copy(original, REPLACEMENTS)
        if updated != original:
            record.content = updated
            record.save(update_fields=["content", "updated_at"])


def restore_previous_photo_copy(apps, schema_editor):
    SiteContent = apps.get_model("theming", "SiteContent")
    backup = SiteContent.objects.filter(key=BACKUP_KEY).first()
    for record in SiteContent.objects.filter(key="public"):
        if backup is not None:
            content = deepcopy(backup.content or {})
        else:
            content = replace_copy(deepcopy(record.content or {}), REVERSE)
        record.content = content
        record.save(update_fields=["content", "updated_at"])
    if backup is not None:
        backup.delete()


class Migration(migrations.Migration):
    dependencies = [
        ("theming", "0015_remove_homepage_quick_links"),
    ]

    operations = [
        migrations.RunPython(update_replacement_photo_copy, restore_previous_photo_copy),
    ]
