# Sync the About identity snapshot added to 0010 after that migration had
# already been applied locally. Frozen here so the applied meaning is stable.
from copy import deepcopy

from django.db import migrations

BACKUP_KEY = "public_before_about_identity_sync"

ABOUT_IDENTITY_SNAPSHOT = {
    "identityTitle": "Proposed brand identity",
    "identity": [
        {"title": "Main tagline", "copy": "Every lesson opens a door."},
        {
            "title": "Supporting statement",
            "copy": "A place where teaching, learning and knowledge come together.",
        },
        {
            "title": "Brand personality",
            "copy": "Thoughtful, knowledgeable, welcoming and dependable.",
        },
        {"title": "Primary audience", "copy": "Schools, teachers, learners and parents."},
        {"title": "Writing style", "copy": "Clear, warm, professional and encouraging."},
    ],
}

ABOUT_PATH = "publicPages.about"


def _get(content, path):
    current = content
    for part in path.split("."):
        if not isinstance(current, dict):
            return None
        current = current.get(part)
        if current is None:
            return None
    return current


def add_about_identity(apps, schema_editor):
    SiteContent = apps.get_model("theming", "SiteContent")
    for record in SiteContent.objects.filter(key="public"):
        original = deepcopy(record.content or {})
        SiteContent.objects.get_or_create(
            key=BACKUP_KEY, defaults={"content": original},
        )
        content = deepcopy(original)
        about = _get(content, ABOUT_PATH)
        if not isinstance(about, dict):
            continue
        changed = False
        for key, value in ABOUT_IDENTITY_SNAPSHOT.items():
            if key not in about:
                about[key] = deepcopy(value)
                changed = True
        if changed:
            record.content = content
            record.save(update_fields=["content", "updated_at"])


def remove_about_identity(apps, schema_editor):
    SiteContent = apps.get_model("theming", "SiteContent")
    backup = SiteContent.objects.filter(key=BACKUP_KEY).first()
    for record in SiteContent.objects.filter(key="public"):
        if backup is not None:
            record.content = deepcopy(backup.content or {})
        else:
            content = deepcopy(record.content or {})
            about = _get(content, ABOUT_PATH)
            if isinstance(about, dict):
                for key, value in ABOUT_IDENTITY_SNAPSHOT.items():
                    if about.get(key) == value:
                        about.pop(key, None)
            record.content = content
        record.save(update_fields=["content", "updated_at"])
    if backup is not None:
        backup.delete()


class Migration(migrations.Migration):
    dependencies = [
        ("theming", "0011_navy_gold_and_managed_ui"),
    ]

    operations = [
        migrations.RunPython(add_about_identity, remove_about_identity),
    ]
