"""Presentation and persistence policy for task payload text."""

import logging

from django.utils.module_loading import import_string

from .conf import get_config

logger = logging.getLogger(__name__)
PAYLOAD_FIELDS = ("args", "kwargs", "result", "error", "traceback")
REDACTED = "[redacted]"


def get_redactor():
    redactor = get_config("REDACT_TASK_DATA")
    if isinstance(redactor, str):
        redactor = import_string(redactor)
    if redactor is not None and not callable(redactor):
        raise TypeError("REDACT_TASK_DATA must be callable, a callable import path, or None")
    return redactor


def task_value(value, *, field, queue, task_name, stored=False):
    """Redact text before truncation; preserve empty, unstored history fields."""
    try:
        text = str.__str__(value) if stored and isinstance(value, str) else repr(value)
    except Exception:
        text = "<value cannot be displayed>"
    if stored and not text:
        return ""
    try:
        redactor = get_redactor()
        if redactor is not None:
            text = redactor(text, field=field, queue=queue, task_name=task_name)
            if not isinstance(text, str):
                raise TypeError("Task data redactor must return text")
            # Do not let a hook's SafeString bypass template autoescaping.
            text = str.__str__(text)
    except Exception:
        # Hook exceptions can contain payload text; log metadata only.
        logger.error("Task data redaction failed: queue=%s task=%s field=%s", queue, task_name, field)
        text = REDACTED
    limit = get_config("PAYLOAD_MAX_LENGTH")
    return text if len(text) <= limit else text[:limit] + "…"


def stored_task_data(data, *, queue, task_name):
    data = data.copy()
    for field in PAYLOAD_FIELDS:
        if field in data:
            data[field] = task_value(data[field], field=field, queue=queue, task_name=task_name, stored=True)
    return data


def display_task_data(data, *, queue):
    """Enforce presentation policy even when a custom backend supplies data."""
    name = data.get("name", "")
    result = stored_task_data(data, queue=queue, task_name=name)
    if "attempts_detail" in data:
        result["attempts_detail"] = [
            stored_task_data(attempt, queue=queue, task_name=name) for attempt in data["attempts_detail"]
        ]
    return result
