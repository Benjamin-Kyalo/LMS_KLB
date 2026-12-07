# Refresh saved public/app wording that described the platform as a proposal,
# a draft or a demonstration. Exact shipped strings are replaced; administrator
# edits are left untouched. The pre-migration document is kept for a verbatim
# reversal.
from copy import deepcopy

from django.db import migrations

BACKUP_KEY = "public_before_live_copy_refresh"

REPLACEMENTS = {
    "No technical setup is needed to explore the platform. Choose your path, open your workspace and build a routine that fits your school.":
        "See how each role uses KLB Elimu, then open your workspace.",
    "Choose your path": "Explore by role",
    "Pick the area that sounds like you. We will show what you can open, what you can do and where to start.":
        "Select a role to see the areas it can access.",
    "Guardians": "Parents / guardians",
    "Guardian workspace": "Parent / guardian workspace",
    "Guardian profile": "Parent / guardian profile",
    "This is a normal web app. A failed save stays unsaved, shows a clear error and leaves the last saved information in place so you can try again.":
        "If a save does not work, that change is not kept. The last saved information stays in place so you can try again.",
    "KLB Elimu is being designed with attention to educational value, responsible technology use, accessibility, data protection and the realities of schools across Kenya.":
        "KLB Elimu is built with attention to educational value, responsible technology use, accessibility, data protection and the realities of schools across Kenya.",
    "The initial platform is intended for schools, teachers, learners, parents and authorised KLB administrators.":
        "KLB Elimu is for schools, teachers, learners, parents and authorised administrators.",
    "Schools can submit registration applications. Access should be activated after the applicable verification and approval process.":
        "Schools can submit registration applications. Access is activated after verification and approval.",
    "The system should provide an approved spreadsheet template to help schools import learner records.":
        "Your school can import learner records from a spreadsheet. Ask your administrator for the current format.",
    "Teachers should be able to upload permitted teaching materials to their assigned classes, subject to file restrictions and school permissions.":
        "Teachers can upload permitted teaching materials to their assigned classes, subject to file restrictions and school permissions.",
    "Teachers should be able to duplicate their own reusable activities and assessments where permitted.":
        "Teachers can duplicate their own activities and assessments where permitted.",
    "Yes. The platform should support the submission formats enabled for each assignment.":
        "Yes. Learners can submit work in the formats enabled for each assignment.",
    "Offline downloads and synchronisation are not part of this application. Resources are available through the web interface where your account has access.":
        "Download availability depends on the resource licence and your school's access settings. Resources available to your account can be used through the web interface.",
    "The platform should support verified parent accounts linked to multiple learner records.":
        "A verified parent or guardian account can be linked to more than one learner.",
    "Protected school records should be updated by authorised school administrators. Contact the school if you notice incorrect information.":
        "Protected school records are updated by authorised school administrators. Contact the school if you notice incorrect information.",
    "Not necessarily. Access depends on the resource's licensing and subscription conditions. Each book should clearly indicate its access requirements.":
        "Not necessarily. Access depends on the resource's licensing and subscription conditions. Each book shows its access requirements.",
    "Access depends on the relevant publishing and licensing conditions. Each book should clearly indicate its access requirements.":
        "Access depends on the relevant publishing and licensing conditions. Each book shows its access requirements.",
    "Accounts should only be used by the authorised user. Sharing account credentials can compromise personal information and access rights.":
        "Accounts may only be used by the authorised user. Sharing account credentials can compromise personal information and access rights.",
    "People learn and interact with digital content in different ways. KLB Elimu should provide practical accessibility options that help users navigate the platform comfortably.":
        "People learn and interact with digital content in different ways. KLB Elimu provides practical accessibility options that help users navigate the platform comfortably.",
    "Schools have different sizes, resources and learning needs. KLB Elimu should provide clear subscription options that make it easier to choose an appropriate level of access.":
        "Compare the subscription options below, then use the Help Centre to confirm current availability and pricing.",
    "Suggested packages": "Subscription options",
    "Suggested access:": "Access overview:",
    "Priority support.": "Support terms are confirmed with KLB.",
    "Final prices, learner limits, content entitlements, storage allowances and support terms must be confirmed by KLB before these packages are published. Do not invent prices or silently assign paid features.":
        "For current pricing, learner limits, content entitlements, storage allowances and support terms, use the Help Centre contact form.",
    "We could not complete that action. Try again, or contact support if the problem continues. Include the reference number shown on this page.":
        "We could not complete that action. Try again. If it continues, contact your school administrator or use the Help Centre.",
    "New to KLB Elimu? Your school administrator can help you get access to the platform.":
        "New to KLB Elimu? You can create a learner, guardian or teacher account, or contact your school administrator for access.",
    "The school database is shared, so accounts created here appear in the administration portal for the same institution.":
        "Accounts created here are linked to your school so staff can manage access and records.",
    "Your submission could not be completed. Your work may still be saved locally if the activity supports offline saving. Check its status before submitting again.":
        "Your submission could not be completed. Check its status before submitting again.",
    "A new teacher account has been created for your school. The teacher can complete the account activation process using the invitation sent to their registered contact.":
        "A new teacher account has been created. It will become active after a school administrator approves it.",
    "Parents & guardians": "Parents / guardians",
    "Parents and Guardians": "Parents / guardians",
    "Content Management": "Learning resources",
    "These are demonstration entries, not an official national school calendar:": "",
    "Generate the admission number automatically using the school's approved numbering pattern. Example demonstration format: ADM-KLB-0003-2026. The actual format should be configurable by each school. The system must check for duplicates before saving.":
        "Generate the admission number using your school's approved numbering pattern. Duplicate numbers are checked before the record is saved.",
    "Demonstration resource — not a published KLB title.": "",
    "This example is for interface demonstration only. It must not be presented as an actual KLB publication or used to imply a real ISBN or publishing record.": "",
    "Use the publisher-approved description. Do not generate a book description from an invented title and attribute it to KLB.":
        "Use the publisher-approved description for each resource.",
    "The platform needs actual examples when it is first demonstrated. The following material is original demonstration content and should be treated as sample content for testing the interface, not an official KLB publication or approved curriculum resource. It should be editable by authorised content administrators.":
        "The worked examples below are editable learning content. They are not official KLB publications or approved curriculum resources.",
    "These are sample digital learning catalogue entries for interface testing, not claims about official KLB titles or approved curriculum resources. Each course should have its own approved grade, curriculum mapping, learning objectives, activities and assessment records before being published.":
        "Browse the learning resources available to your school. Each record shows its own access conditions and curriculum information.",
}

REMOVED_NOTES = {
    "publicPages.terms.note":
        "The final Terms of Use must be reviewed and approved by KLB's legal team before publication.",
    "publicPages.acceptableUse.note":
        "The final Acceptable Use Policy must be reviewed and approved by KLB's legal and data protection teams before publication.",
    "publicPages.privacy.note":
        "The final Privacy Notice, Terms of Use, Children's Data Policy and other legal documents must be reviewed and approved by KLB's legal and data protection teams before publication.",
}

SHIPPED_SAMPLE_EVENTS = [
    "School Opening Day", "Mid-Term Learning Review", "Assessment Period",
    "Parent Engagement Day", "End-of-Term Activities",
]


def replace_copy(value):
    if isinstance(value, dict):
        return {key: replace_copy(child) for key, child in value.items()}
    if isinstance(value, list):
        return [replace_copy(child) for child in value]
    if isinstance(value, str):
        return REPLACEMENTS.get(value, value)
    return value


def get_path(value, path):
    for key in path.split("."):
        if not isinstance(value, dict) or key not in value:
            return None
        value = value[key]
    return value


def pop_path(value, path, expected):
    keys = path.split(".")
    node = value
    for key in keys[:-1]:
        if not isinstance(node, dict) or key not in node:
            return
        node = node[key]
    if isinstance(node, dict) and node.get(keys[-1]) == expected:
        node.pop(keys[-1], None)


def update_live_copy(apps, schema_editor):
    SiteContent = apps.get_model("theming", "SiteContent")
    for record in SiteContent.objects.filter(key="public"):
        original = deepcopy(record.content or {})
        SiteContent.objects.get_or_create(
            key=BACKUP_KEY, defaults={"content": original},
        )
        content = replace_copy(original)
        for path, expected in REMOVED_NOTES.items():
            pop_path(content, path, expected)
        school = content.get("appPages", {}).get("school", {}) if isinstance(content, dict) else {}
        academic = school.get("academicSetup", {}) if isinstance(school, dict) else {}
        if isinstance(academic, dict) and academic.get("sampleEvents") == SHIPPED_SAMPLE_EVENTS:
            academic["sampleEvents"] = []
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
        ("theming", "0016_update_replacement_photo_copy"),
    ]

    operations = [
        migrations.RunPython(update_live_copy, restore_live_copy),
    ]
