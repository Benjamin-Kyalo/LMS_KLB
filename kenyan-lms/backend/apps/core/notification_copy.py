"""Exact, managed wording for server-created notification bodies.

Copy is read from the public ``SiteContent`` document under ``appPages`` and
falls back to the shipped defaults when no row (or no usable value) exists.
Paths are explicit tuples of stored keys; nothing is matched by body text.
This module only reads content: it never writes records or audit entries, and
placeholder values are rendered into the returned string only.
"""
import re

from apps.theming.models import SiteContent
from apps.theming.site_content import DEFAULT_SITE_CONTENT, PUBLIC_SITE_KEY

PLACEHOLDER_RE = re.compile(r"\[([^\[\]]+)\]")

# Explicit lookups into appPages.notifications. The keys mirror the canonical
# blueprint in apps.theming.app_content so callers cannot request a fuzzy match.
NOTIFICATION_COPY_PATHS = {
    "school.accountApproved": ("notifications", "school", "accountApproved"),
    "school.teacherCreated": ("notifications", "school", "teacherCreated"),
    "school.learnerRegistered": ("notifications", "school", "learnerRegistered"),
    "school.incompleteSetup": ("notifications", "school", "incompleteSetup"),
    "school.subscriptionReminder": ("notifications", "school", "subscriptionReminder"),
    "teacher.classAssigned": ("notifications", "teacher", "classAssigned"),
    "teacher.learnerAdded": ("notifications", "teacher", "learnerAdded"),
    "teacher.submissionReceived": ("notifications", "teacher", "submissionReceived"),
    "teacher.deadlineApproaching": ("notifications", "teacher", "deadlineApproaching"),
    "teacher.resourcePublished": ("notifications", "teacher", "resourcePublished"),
    "teacher.markingReminder": ("notifications", "teacher", "markingReminder"),
    "learner.lessonPublished": ("notifications", "learner", "lessonPublished"),
    "learner.newAssignment": ("notifications", "learner", "newAssignment"),
    "learner.assignmentReminder": ("notifications", "learner", "assignmentReminder"),
    "learner.feedbackAvailable": ("notifications", "learner", "feedbackAvailable"),
    "learner.newAssessment": ("notifications", "learner", "newAssessment"),
    "learner.lessonCompleted": ("notifications", "learner", "lessonCompleted"),
    "learner.resourceOffline": ("notifications", "learner", "resourceOffline"),
    "parent.announcement": ("notifications", "parent", "announcement"),
    "parent.resultAvailable": ("notifications", "parent", "resultAvailable"),
    "parent.attendanceUpdate": ("notifications", "parent", "attendanceUpdate"),
    "parent.feedbackAvailable": ("notifications", "parent", "feedbackAvailable"),
    "parent.reportAvailable": ("notifications", "parent", "reportAvailable"),
    "platform.maintenance": ("notifications", "platform", "maintenance"),
    "platform.feature": ("notifications", "platform", "feature"),
    "platform.security": ("notifications", "platform", "security"),
}


def render_placeholders(template, placeholders=None):
    """Replace known ``[Placeholder]`` labels, leaving unknown ones intact."""
    if not isinstance(template, str):
        return ""
    values = placeholders or {}

    def replace(match):
        label = match.group(1)
        if label not in values:
            return match.group(0)
        value = values[label]
        return "" if value is None else str(value)

    return PLACEHOLDER_RE.sub(replace, template)


def _walk(mapping, path):
    """Read an exact path, returning None for missing or non-text values."""
    current = mapping
    for part in path:
        if isinstance(part, int):
            if not isinstance(current, (list, tuple)) or len(current) <= part:
                return None
            current = current[part]
        elif isinstance(current, dict) and part in current:
            current = current[part]
        else:
            return None
    return current if isinstance(current, str) else None


def _managed_app_pages():
    record = SiteContent.objects.filter(key=PUBLIC_SITE_KEY).first()
    if record is None or not isinstance(record.content, dict):
        return None
    app_pages = record.content.get("appPages")
    return app_pages if isinstance(app_pages, dict) else None


def _default_app_pages():
    app_pages = DEFAULT_SITE_CONTENT.get("appPages")
    return app_pages if isinstance(app_pages, dict) else {}


def app_page_copy(path, placeholders=None):
    """Return exact copy at an explicit ``appPages`` path, rendered safely."""
    path = tuple(path)
    managed = _walk(_managed_app_pages(), path)
    if managed is None or not managed.strip():
        managed = _walk(_default_app_pages(), path)
    if managed is None:
        raise KeyError("No appPages copy at " + ".".join(str(part) for part in path))
    return render_placeholders(managed, placeholders)


def notification_copy(key, placeholders=None):
    """Return the managed body for a known notification copy key."""
    try:
        path = NOTIFICATION_COPY_PATHS[key]
    except KeyError as exc:
        raise ValueError(f"Unknown notification copy key: {key}") from exc
    return app_page_copy(path, placeholders)
