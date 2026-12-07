# Remove the retired public-homepage "On this page" ribbon. The UI, managed
# defaults and style allowlist no longer include it; this migration drops the
# saved copy so existing installations match the shipped document. The exact
# pre-migration document is kept for a verbatim reversal.
from copy import deepcopy

from django.db import migrations

BACKUP_KEY = "public_before_homepage_quicklinks"
STYLE_KEY = "quick-links"
UI_KEY = "onThisPage"

REMOVED_QUICK_LINKS = {
    "title": "On this page",
    "links": [
        {"label": "Introduction", "href": "/#introduction"},
        {"label": "What you can do", "href": "/#capabilities"},
        {"label": "Digital Library", "href": "/#library"},
        {"label": "Teachers", "href": "/#teachers"},
        {"label": "Learners", "href": "/#learners"},
        {"label": "Parents", "href": "/#parents"},
        {"label": "How it works", "href": "/#how-it-works"},
        {"label": "Questions", "href": "/#faq"},
    ],
}
REMOVED_STYLE = {
    "background": "",
    "text": "",
    "accent": "",
    "border": "",
    "radius": "",
    "spacing": "",
}


def remove_homepage_quick_links(apps, schema_editor):
    SiteContent = apps.get_model("theming", "SiteContent")
    for record in SiteContent.objects.filter(key="public"):
        original = deepcopy(record.content or {})
        SiteContent.objects.get_or_create(
            key=BACKUP_KEY, defaults={"content": original},
        )
        content = deepcopy(original)
        changed = False
        if "quickLinks" in content:
            content.pop("quickLinks", None)
            changed = True
        public_pages = content.get("publicPages")
        if isinstance(public_pages, dict):
            ui = public_pages.get("ui")
            if isinstance(ui, dict) and UI_KEY in ui:
                ui.pop(UI_KEY, None)
                changed = True
        styles = content.get("styles")
        if isinstance(styles, dict) and STYLE_KEY in styles:
            styles.pop(STYLE_KEY, None)
            changed = True
        if changed:
            record.content = content
            record.save(update_fields=["content", "updated_at"])


def restore_homepage_quick_links(apps, schema_editor):
    SiteContent = apps.get_model("theming", "SiteContent")
    backup = SiteContent.objects.filter(key=BACKUP_KEY).first()
    for record in SiteContent.objects.filter(key="public"):
        if backup is not None:
            content = deepcopy(backup.content or {})
        else:
            content = deepcopy(record.content or {})
            content.setdefault("quickLinks", deepcopy(REMOVED_QUICK_LINKS))
            public_pages = content.setdefault("publicPages", {})
            if isinstance(public_pages, dict):
                ui = public_pages.setdefault("ui", {})
                if isinstance(ui, dict):
                    ui.setdefault(UI_KEY, "On this page")
            styles = content.setdefault("styles", {})
            if isinstance(styles, dict):
                styles.setdefault(STYLE_KEY, deepcopy(REMOVED_STYLE))
        record.content = content
        record.save(update_fields=["content", "updated_at"])
    if backup is not None:
        backup.delete()


class Migration(migrations.Migration):
    dependencies = [
        ("theming", "0014_remove_dashboard_roadmap_copy"),
    ]

    operations = [
        migrations.RunPython(remove_homepage_quick_links, restore_homepage_quick_links),
    ]
