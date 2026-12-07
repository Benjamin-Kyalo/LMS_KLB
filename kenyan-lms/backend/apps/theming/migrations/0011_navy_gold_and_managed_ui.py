# Generated for the blueprint visual direction and managed public UI labels.
from copy import deepcopy

from django.db import migrations

BACKUP_KEY = "public_before_ui_labels"

PUBLIC_UI_SNAPSHOT = {
    "opensNewTab": "Opens in a new tab",
    "siteAnnouncement": "Site announcement",
    "dismissAnnouncement": "Dismiss announcement",
    "dismiss": "Dismiss",
    "onThisPage": "On this page",
    "chooseRole": "Choose a role to preview",
    "results": "results",
    "sendingEnquiry": "Sending enquiry…",
    "workspaceDashboard": "dashboard",
    "menu": "Menu",
    "closeMenu": "Close menu",
    "backToTop": "Back to top",
    "libraryNavigation": "Library navigation",
    "publicNavigation": "Public navigation",
}

LIBRARY_UI_SNAPSHOT = {
    "bookSearchPlaceholder": "Search by book title, subject, grade or keyword...",
    "resourceSearchPlaceholder": "Search resources by title, subject or grade...",
    "previous": "Previous",
    "next": "Next",
    "refresh": "Refresh",
    "refreshing": "Refreshing...",
    "loading": "Opening your learning resources...",
    "noBooks": "No books found",
    "noBooksHint": "Try a different search, or check again after the catalogue is updated.",
    "noResources": "No resources found",
    "noResourcesHint": "Try changing your search or exploring another category.",
    "schoolAccess": "School licensed",
    "downloadable": "Downloadable",
    "online": "Online",
    "viewResource": "View resource",
    "preparing": "Preparing resource",
    "close": "Close",
    "downloadFile": "Download file",
    "openExternal": "Open external resource",
    "noPreview": "This resource has no previewable file.",
    "all": "All",
    "searchLabel": "Search resources",
    "level": "Level",
    "learningArea": "Learning area",
    "collection": "Collection",
    "type": "Type",
    "keyword": "Keyword",
    "subject": "Subject",
    "class": "Class",
    "sort": "Sort",
    "exampleKeyword": "e.g. fractions",
}

NEW_CONTENT = {
    "publicPages.ui": PUBLIC_UI_SNAPSHOT,
    "publicPages.library.ui": LIBRARY_UI_SNAPSHOT,
}

PALETTE = {
    "name": "KLB Navy and Gold",
    "slug": "klb-navy-gold",
    "description": (
        "Blueprint colour direction: navy for navigation and important actions, "
        "gold for highlights, and warm neutral reading surfaces. The three text "
        "shades reach WCAG AA contrast on white."
    ),
    "source_label": "KLB Elimu content blueprint",
    "shades": {
        900: "#071A33",
        800: "#0F2D52",
        700: "#1B4F82",
        600: "#2D6DA8",
        500: "#C9971E",
        400: "#E9B73C",
        300: "#F6D67A",
        200: "#FFF0C2",
        100: "#FFF9E8",
    },
}

PREVIOUS_ACTIVE_SLUG = "plum-harvest"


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


def add_managed_ui(apps, schema_editor):
    SiteContent = apps.get_model("theming", "SiteContent")
    for record in SiteContent.objects.filter(key="public"):
        original = deepcopy(record.content or {})
        SiteContent.objects.get_or_create(
            key=BACKUP_KEY, defaults={"content": original},
        )
        content = deepcopy(original)
        changed = False
        for path, value in NEW_CONTENT.items():
            if _get(content, path) is None:
                changed = _set(content, path, value) or changed
        if changed:
            record.content = content
            record.save(update_fields=["content", "updated_at"])


def remove_managed_ui(apps, schema_editor):
    SiteContent = apps.get_model("theming", "SiteContent")
    backup = SiteContent.objects.filter(key=BACKUP_KEY).first()
    for record in SiteContent.objects.filter(key="public"):
        if backup is not None:
            record.content = deepcopy(backup.content or {})
        else:
            content = deepcopy(record.content or {})
            for path in NEW_CONTENT:
                parts = path.split(".")
                parent = _get(content, ".".join(parts[:-1]))
                if isinstance(parent, dict):
                    parent.pop(parts[-1], None)
            record.content = content
        record.save(update_fields=["content", "updated_at"])
    if backup is not None:
        backup.delete()


def seed_and_activate_navy_gold(apps, schema_editor):
    ThemePalette = apps.get_model("theming", "ThemePalette")
    fields = {
        "name": PALETTE["name"],
        "description": PALETTE["description"],
        "source_label": PALETTE["source_label"],
        "is_builtin": True,
    }
    fields.update({
        f"shade_{step}": colour
        for step, colour in PALETTE["shades"].items()
    })
    record, _ = ThemePalette.objects.get_or_create(
        slug=PALETTE["slug"],
        defaults={**fields, "is_active": False},
    )
    changed = False
    for field, value in fields.items():
        if getattr(record, field) != value:
            setattr(record, field, value)
            changed = True
    if changed:
        record.save()
    ThemePalette.objects.exclude(pk=record.pk).filter(is_active=True).update(
        is_active=False
    )
    if not record.is_active:
        record.is_active = True
        record.save(update_fields=["is_active", "updated_at"])


def restore_previous_palette(apps, schema_editor):
    ThemePalette = apps.get_model("theming", "ThemePalette")
    previous = ThemePalette.objects.filter(slug=PREVIOUS_ACTIVE_SLUG).first()
    if previous is None:
        return
    ThemePalette.objects.exclude(pk=previous.pk).filter(is_active=True).update(
        is_active=False
    )
    if not previous.is_active:
        previous.is_active = True
        previous.save(update_fields=["is_active", "updated_at"])


class Migration(migrations.Migration):

    dependencies = [
        ("theming", "0010_add_app_pages_and_pricing"),
    ]

    operations = [
        migrations.RunPython(add_managed_ui, remove_managed_ui),
        migrations.RunPython(seed_and_activate_navy_gold, restore_previous_palette),
    ]
