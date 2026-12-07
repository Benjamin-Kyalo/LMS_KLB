# Remove proposal wording from the saved public content document. Applied after
# 0009-0012 so existing databases receive the same live-product language as the
# shipped defaults. Frozen here; earlier migrations keep their applied meaning.
from copy import deepcopy

from django.db import migrations

BACKUP_KEY = "public_before_live_language"

OLD_DISCLAIMER = (
    "A proposed digital learning initiative associated with Kenya "
    "Literature Bureau PLC, subject to organisational approval."
)
OLD_ABOUT_INTRO = (
    "KLB Elimu is a proposed digital learning ecosystem developed "
    "around the needs of Kenyan schools and the people who make "
    "learning possible."
)
NEW_ABOUT_INTRO = (
    "KLB Elimu is a digital learning ecosystem developed "
    "around the needs of Kenyan schools and the people who make "
    "learning possible."
)
OLD_FAQ_ANSWER = (
    "KLB Elimu is a proposed digital learning ecosystem "
    "that brings together school management, teaching and "
    "learning activities, assessments and digital "
    "educational resources."
)
NEW_FAQ_ANSWER = (
    "KLB Elimu is a digital learning ecosystem "
    "that brings together school management, teaching and "
    "learning activities, assessments and digital "
    "educational resources."
)
OLD_TERMS_INTRO = (
    "These terms set out the expected way to use KLB Elimu while "
    "the proposed initiative is being reviewed."
)
NEW_TERMS_INTRO = "These terms set out the expected way to use KLB Elimu."

REPLACEMENTS = (
    ("footer.disclaimer", OLD_DISCLAIMER, ""),
    (
        "hero.eyebrow",
        "A proposed digital learning ecosystem",
        "A digital learning ecosystem",
    ),
    ("publicPages.about.introduction.0", OLD_ABOUT_INTRO, NEW_ABOUT_INTRO),
    ("publicPages.about.identityTitle", "Proposed brand identity", "Brand identity"),
    ("publicPages.faq.groups.0.items.0.answer", OLD_FAQ_ANSWER, NEW_FAQ_ANSWER),
    ("publicPages.terms.introduction.0", OLD_TERMS_INTRO, NEW_TERMS_INTRO),
    ("auth.login.footnote", OLD_DISCLAIMER, ""),
)


def _child(current, part):
    if isinstance(current, dict):
        return current.get(part)
    if isinstance(current, list) and part.isdigit():
        index = int(part)
        return current[index] if 0 <= index < len(current) else None
    return None


def _get(content, path):
    current = content
    for part in path.split("."):
        current = _child(current, part)
        if current is None:
            return None
    return current


def _set(content, path, value):
    parts = path.split(".")
    current = content
    for part in parts[:-1]:
        current = _child(current, part)
        if current is None:
            return False
    key = parts[-1]
    if isinstance(current, dict):
        current[key] = deepcopy(value)
        return True
    if isinstance(current, list) and key.isdigit():
        index = int(key)
        if 0 <= index < len(current):
            current[index] = deepcopy(value)
            return True
    return False


def apply_live_language(apps, schema_editor):
    SiteContent = apps.get_model("theming", "SiteContent")
    for record in SiteContent.objects.filter(key="public"):
        original = deepcopy(record.content or {})
        SiteContent.objects.get_or_create(
            key=BACKUP_KEY, defaults={"content": original},
        )
        content = deepcopy(original)
        changed = False
        for path, old, new in REPLACEMENTS:
            if _get(content, path) == old:
                changed = _set(content, path, new) or changed
        if changed:
            record.content = content
            record.save(update_fields=["content", "updated_at"])


def restore_proposal_language(apps, schema_editor):
    SiteContent = apps.get_model("theming", "SiteContent")
    backup = SiteContent.objects.filter(key=BACKUP_KEY).first()
    for record in SiteContent.objects.filter(key="public"):
        if backup is not None:
            record.content = deepcopy(backup.content or {})
        else:
            content = deepcopy(record.content or {})
            changed = False
            for path, old, new in REPLACEMENTS:
                if _get(content, path) == new:
                    changed = _set(content, path, old) or changed
            record.content = content
        record.save(update_fields=["content", "updated_at"])
    if backup is not None:
        backup.delete()


class Migration(migrations.Migration):
    dependencies = [
        ("theming", "0012_sync_about_identity"),
    ]

    operations = [
        migrations.RunPython(apply_live_language, restore_proposal_language),
    ]
