"""Shared, payload-free failure markers independent of the history database."""

import logging
from datetime import datetime, timezone

from dj_huey_panel.conf import history_enabled

logger = logging.getLogger(__name__)
HEALTH_KEY = "__dj_huey_panel__:history_recording_failure:v1"
OPERATIONS = frozenset(
    {
        "enqueued",
        "scheduled",
        "executing",
        "complete",
        "retrying",
        "revoked",
        "expired",
        "canceled",
        "locked",
        "interrupted",
        "timeout",
        "rate-limited",
        "error",
        "outcome",
    }
)


def report_recording_failure(huey, *, operation, error_type):
    marker = {
        "version": 1,
        "failed_at": datetime.now(timezone.utc).isoformat(),
        "operation": operation if operation in OPERATIONS else "signal",
        "error_type": error_type if isinstance(error_type, str) and error_type.isidentifier() else "Exception",
    }
    try:
        # This is queue metadata, not a task result. Public put/get APIs work
        # even when task result storage is disabled.
        huey.put(HEALTH_KEY, marker)
    except Exception:
        logger.warning("Unable to publish history recording failure marker")


def read_recording_health(huey):
    if not history_enabled():
        return {"enabled": False, "status": "disabled"}
    try:
        marker = huey.get(HEALTH_KEY, peek=True)
        if marker is None:
            return {"enabled": True, "status": "no_failures"}
        if not isinstance(marker, dict) or marker.get("version") != 1:
            raise ValueError("Invalid health marker")
        failed_at = datetime.fromisoformat(marker["failed_at"])
        operation = marker["operation"]
        error_type = marker["error_type"]
        if (
            failed_at.tzinfo is None
            or operation not in OPERATIONS | {"signal"}
            or not isinstance(error_type, str)
            or not error_type.isidentifier()
        ):
            raise ValueError("Invalid health marker")
        return {
            "enabled": True,
            "status": "failure",
            "failed_at": failed_at,
            "operation": operation,
            "error_type": error_type,
        }
    except Exception:
        logger.warning("Unable to read history recording health")
        return {"enabled": True, "status": "unavailable"}
