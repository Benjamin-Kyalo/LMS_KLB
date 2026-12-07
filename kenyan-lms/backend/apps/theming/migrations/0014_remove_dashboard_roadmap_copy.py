# Remove the managed copy that fed the dashboard guided-path panel. The panel
# itself was removed from Dashboard.jsx; this migration also drops the saved
# entries so the stored document matches the shipped defaults.
from copy import deepcopy

from django.db import migrations

BACKUP_KEY = "public_before_dashboard_roadmap_removal"

REMOVALS = {
    "dashboards.klbAdmin.sections": (
        "Needs your attention",
        {
            "title": "Needs your attention",
            "copy": (
                "A practical list of outstanding activities, including: "
                "Schools awaiting verification. Expiring subscriptions. "
                "Unpublished learning content. Unresolved support requests. "
                "Failed notification deliveries."
            ),
        },
        1,
    ),
    "dashboards.schoolAdmin.sections": (
        "Items Requiring Attention",
        {
            "title": "Items Requiring Attention",
            "copy": (
                "A few things may need your attention. Review incomplete "
                "registrations, missing learner information, pending teacher "
                "assignments and other outstanding school activities."
            ),
        },
        1,
    ),
    "dashboards.teacher.sections": (
        "To Do",
        {
            "title": "To Do",
            "copy": (
                "Keep track of work that needs your attention, including "
                "assignments awaiting marking and upcoming learning activities."
            ),
        },
        1,
    ),
}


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
    return False


def remove_roadmap_copy(apps, schema_editor):
    SiteContent = apps.get_model("theming", "SiteContent")
    for record in SiteContent.objects.filter(key="public"):
        original = deepcopy(record.content or {})
        SiteContent.objects.get_or_create(
            key=BACKUP_KEY, defaults={"content": original},
        )
        content = deepcopy(original)
        changed = False
        for path, (title, _snapshot, _index) in REMOVALS.items():
            sections = _get(content, path)
            if not isinstance(sections, list):
                continue
            kept = [
                entry for entry in sections
                if not (isinstance(entry, dict) and entry.get("title") == title)
            ]
            if len(kept) != len(sections):
                _set(content, path, kept)
                changed = True
        if changed:
            record.content = content
            record.save(update_fields=["content", "updated_at"])


def restore_roadmap_copy(apps, schema_editor):
    SiteContent = apps.get_model("theming", "SiteContent")
    backup = SiteContent.objects.filter(key=BACKUP_KEY).first()
    for record in SiteContent.objects.filter(key="public"):
        if backup is not None:
            record.content = deepcopy(backup.content or {})
        else:
            content = deepcopy(record.content or {})
            changed = False
            for path, (title, snapshot, index) in REMOVALS.items():
                sections = _get(content, path)
                if not isinstance(sections, list):
                    continue
                if any(
                    isinstance(entry, dict) and entry.get("title") == title
                    for entry in sections
                ):
                    continue
                sections.insert(min(index, len(sections)), deepcopy(snapshot))
                changed = True
            record.content = content
        record.save(update_fields=["content", "updated_at"])
    if backup is not None:
        backup.delete()


class Migration(migrations.Migration):
    dependencies = [
        ("theming", "0013_remove_proposed_language"),
    ]

    operations = [
        migrations.RunPython(remove_roadmap_copy, restore_roadmap_copy),
    ]
