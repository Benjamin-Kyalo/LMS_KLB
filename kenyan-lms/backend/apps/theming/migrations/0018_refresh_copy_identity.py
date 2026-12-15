# Refresh saved public copy after the content and identity review. Exact
# shipped strings are replaced, the shipped accessibility feature list is
# updated, and invented subscription tiers are removed. Administrator edits
# are left untouched. The pre-migration document is kept for a verbatim
# reversal.
from copy import deepcopy

from django.db import migrations

BACKUP_KEY = "public_before_copy_identity_refresh"

REPLACEMENTS = {
    # Hero and introduction
    "A digital learning ecosystem": "A digital learning environment",
    "A better-connected way to learn": "Why KLB Elimu",
    "Everything learning needs, brought closer.":
        "The work of learning, brought closer.",
    "Explore School Management": "See school tools",
    "Discover Teacher Tools": "See teaching tools",
    "Explore Learning": "See learning tools",
    "Browse Learning Resources": "Browse learning resources",
    "Explore the Teacher Portal": "Open the teacher portal",
    "Explore the Learner Portal": "Open the learner portal",
    "Register Your School": "Register your school",
    "Sign In to KLB Elimu": "Sign in to KLB Elimu",
    # Trust, routines and journey
    "Why schools choose KLB Elimu": "Why KLB Elimu",
    "A day in the ecosystem": "Across the school day",
    "Move between courses, records and the digital library without leaving the ecosystem.":
        "Move between courses, records and the digital library without leaving KLB Elimu.",
    # Workspaces and roles
    "Textbooks, chapters, resources and competency based outcomes stay linked to the lessons teachers use.":
        "Textbooks, chapters, resources and competency-based outcomes stay linked to the lessons teachers use.",
    "Students & learners": "Learners",
    "Plan lessons, keep class records, mark work and use curriculum tools in one calm workspace.":
        "Plan lessons, keep class records, mark work and use curriculum tools in one place.",
    # Library
    "Explore a growing collection of available educational publications and learning resources from KLB and other approved content providers. Browse by education level, grade, subject, language and resource type.":
        "Explore educational publications and learning resources available in the KLB catalogue. Browse by education level, grade, subject, language and resource type.",
    "Explore a growing collection of available educational publications and learning resources from KLB and other approved content providers.":
        "Explore educational publications and learning resources available in the KLB catalogue.",
    "See published titles from the catalogue. Full book access depends on your school licence and is managed by your administrator.":
        "See published titles from the catalogue. Full book access depends on the access your school has arranged and is managed by your administrator.",
    # About and FAQ identity wording
    "KLB Elimu is a digital learning ecosystem developed around the needs of Kenyan schools and the people who make learning possible.":
        "KLB Elimu is a digital learning environment developed around the needs of Kenyan schools and the people who make learning possible.",
    "KLB Elimu is a digital learning ecosystem that brings together school management, teaching and learning activities, assessments and digital educational resources.":
        "KLB Elimu is a digital learning environment that brings together school management, teaching and learning activities, assessments and digital educational resources.",
    # Accessibility
    "Make Learning Work for You": "Make learning work for you",
    "People learn and interact with digital content in different ways. KLB Elimu provides practical accessibility options that help users navigate the platform comfortably.":
        "People learn and interact with digital content in different ways. KLB Elimu provides practical accessibility features that help users navigate the platform comfortably.",
    "People learn and interact with digital content in different ways. KLB Elimu should provide practical accessibility options that help users navigate the platform comfortably.":
        "People learn and interact with digital content in different ways. KLB Elimu provides practical accessibility features that help users navigate the platform comfortably.",
    "Accessibility settings": "Accessibility features",
    "Choose the display settings that make the platform easier for you to use. Your preferences should be saved to your account where supported.":
        "The platform follows the display, zoom, contrast and motion settings you choose in your browser or operating system. If something does not behave as expected, contact your school administrator.",
    "Where a learner requires additional support, schools should be able to make appropriate arrangements without unnecessarily exposing sensitive personal information.":
        "Where a learner needs additional support, the school can make appropriate arrangements without unnecessarily exposing sensitive personal information.",
    # Messages
    "Your school is not just creating an account. It is preparing a learning environment. Begin by confirming the official school details.":
        "Confirm the official school details to begin setting up your learning environment.",
    "Your school's package is approaching its review date. Review the current configuration with your administrator.":
        "Your school's subscription is approaching its review date. Review the current arrangement with your administrator.",
    # Pricing
    "Subscription options": "How access is arranged",
    "For current pricing, learner limits, content entitlements, storage allowances and support terms, use the Help Centre contact form.":
        "Pricing, learner limits, content entitlements, storage allowances and support terms are confirmed with KLB before access begins.",
}

PATH_REPLACEMENTS = (
    ("hero.secondaryLabel", "School Registration", "Register your school"),
    ("audiences.parents.actionLabel", "Explore Parent Access", "Open the parent portal"),
    ("capabilities.cards.3.actionLabel", "Explore Parent Access", "See parent access"),
    (
        "publicPages.pricing.pageTitle",
        "Plans that fit your school.",
        "Access and subscriptions",
    ),
    (
        "publicPages.pricing.title",
        "Plans that fit your school.",
        "Access is arranged with KLB.",
    ),
)

SHIPPED_ACCESSIBILITY_SETTINGS = [
    "Text size",
    "High contrast",
    "Reduced motion",
    "Improved text spacing",
    "Keyboard navigation",
    "Screen-reader compatibility",
    "Captions, where available",
    "Audio learning, where available",
]

NEW_ACCESSIBILITY_SETTINGS = [
    "Keyboard navigation for every control",
    "Visible focus indicators",
    "Motion that follows your reduced-motion setting",
    "Text that reflows when you zoom",
    "Screen-reader names and live announcements",
    "Captions and audio where a resource provides them",
]

ACCESSIBILITY_SETTINGS_PATHS = (
    "publicPages.accessibility.settings",
    "appPages.support.accessibility.settings",
)

SHIPPED_PRICING_INTRO = [
    "Compare the subscription options below, then use the Help Centre to "
    "confirm current availability and pricing."
]

NEW_PRICING_INTRO = [
    "KLB Elimu is provided to schools through access arrangements confirmed "
    "directly with KLB.",
    "An arrangement sets out the learner and staff accounts, the learning "
    "tools and the catalogue resources available to a school.",
    "Use the Help Centre to ask about current options, learner numbers and "
    "pricing.",
]

SHIPPED_PACKAGE_NAMES = ["Starter", "School", "School Plus", "Institutional"]


def replace_copy(value):
    if isinstance(value, dict):
        return {key: replace_copy(child) for key, child in value.items()}
    if isinstance(value, list):
        return [replace_copy(child) for child in value]
    if isinstance(value, str):
        return REPLACEMENTS.get(value, value)
    return value


def get_node(tree, path):
    node = tree
    for part in path.split("."):
        if isinstance(node, list):
            try:
                node = node[int(part)]
            except (ValueError, IndexError):
                return None
        elif isinstance(node, dict):
            if part not in node:
                return None
            node = node[part]
        else:
            return None
    return node


def set_node(tree, path, value):
    parts = path.split(".")
    node = tree
    for part in parts[:-1]:
        node = node[int(part)] if isinstance(node, list) else node[part]
    last = parts[-1]
    if isinstance(node, list):
        node[int(last)] = value
    else:
        node[last] = value


def update_live_copy(apps, schema_editor):
    SiteContent = apps.get_model("theming", "SiteContent")
    for record in SiteContent.objects.filter(key="public"):
        original = deepcopy(record.content or {})
        SiteContent.objects.get_or_create(
            key=BACKUP_KEY, defaults={"content": original},
        )
        content = replace_copy(original)

        for path in ACCESSIBILITY_SETTINGS_PATHS:
            if get_node(content, path) == SHIPPED_ACCESSIBILITY_SETTINGS:
                set_node(content, path, list(NEW_ACCESSIBILITY_SETTINGS))

        pricing = get_node(content, "publicPages.pricing")
        if isinstance(pricing, dict):
            if pricing.get("introduction") == SHIPPED_PRICING_INTRO:
                pricing["introduction"] = list(NEW_PRICING_INTRO)
            packages = pricing.get("packages")
            if isinstance(packages, list) and len(packages) == len(
                SHIPPED_PACKAGE_NAMES
            ):
                names = [
                    plan.get("name") for plan in packages if isinstance(plan, dict)
                ]
                if names == SHIPPED_PACKAGE_NAMES:
                    pricing["packages"] = []

        for path, expected, replacement in PATH_REPLACEMENTS:
            if get_node(content, path) == expected:
                set_node(content, path, replacement)

        if content != original:
            record.content = content
            record.save(update_fields=["content", "updated_at"])


def restore_live_copy(apps, schema_editor):
    SiteContent = apps.get_model("theming", "SiteContent")
    backup = SiteContent.objects.filter(key=BACKUP_KEY).first()
    for record in SiteContent.objects.filter(key="public"):
        if backup is not None:
            record.content = deepcopy(backup.content or {})
        record.save(update_fields=["content", "updated_at"])
    if backup is not None:
        backup.delete()


class Migration(migrations.Migration):
    dependencies = [
        ("theming", "0017_update_live_copy"),
    ]

    operations = [
        migrations.RunPython(update_live_copy, restore_live_copy),
    ]
