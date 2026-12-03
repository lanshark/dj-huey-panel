"""Read-only presentation backend for Huey 2.6 and 3.x."""

import logging
from dataclasses import dataclass

from django.core.paginator import Page, Paginator
from django.db.models import Q
from django.utils.module_loading import import_string
from huey.constants import EmptyData
from huey.exceptions import TaskException

from .conf import get_config, history_enabled, normalize_eta
from .payloads import stored_task_data, task_value
from .queues import consumer_settings, discover_tasks, get_queue

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class TaskListPage:
    page: Page
    truncated: bool = False
    error: str = ""


def get_backend(name):
    return import_string(get_config("BACKEND"))(name, get_queue(name))


class HueyBackend:
    def __init__(self, name, huey):
        self.name = name
        self.huey = huey

    def configuration(self):
        return {
            "Queue alias": self.name,
            "Storage name": self.huey.name,
            "Storage class": type(self.huey.storage).__name__,
            "Immediate mode": self.huey.immediate,
            "Store results": self.huey.results,
            "Store None results": self.huey.store_none,
            "UTC": self.huey.utc,
            "History tracking": bool(history_enabled()),
        }

    def consumers(self):
        return consumer_settings(self.name)

    def summary(self):
        try:
            return {
                "pending": self.huey.pending_count(),
                "scheduled": self.huey.scheduled_count(),
                "error": "",
            }
        except Exception:
            logger.exception("Unable to inspect Huey queue %s", self.name)
            return {
                "pending": None,
                "scheduled": None,
                "error": "Queue storage is unavailable. Check the server logs.",
            }

    def registered_tasks(self):
        discover_tasks()
        # Huey has no public registry enumeration API. Keep access isolated here.
        return sorted(self.huey._registry._registry)

    def periodic_tasks(self):
        discover_tasks()
        return [
            {
                "name": self.huey._registry.task_to_string(type(task)),
                "schedule": "Defined by the task's schedule predicate",
            }
            for task in self.huey._registry.periodic_tasks
        ]

    def _task(self, task, status):
        name = self.huey._registry.task_to_string(type(task))
        return {
            "id": task.id,
            "name": name,
            "status": status,
            "eta": normalize_eta(task.eta, self.huey.utc),
            "priority": task.priority,
            "retries": task.retries,
            "args": task_value(task.args, field="args", queue=self.name, task_name=name),
            "kwargs": task_value(task.kwargs, field="kwargs", queue=self.name, task_name=name),
        }

    def _snapshot(self, source):
        discover_tasks()
        limit = get_config("INSPECTION_LIMIT")
        method = self.huey.pending if source == "pending" else self.huey.scheduled
        tasks = method(limit=limit + 1)
        status = "PENDING" if source == "pending" else "SCHEDULED"
        return [self._task(task, status) for task in tasks[:limit]], len(tasks) > limit

    def _history_tasks(self, search, page, status):
        from .history.models import TaskRecord

        records = TaskRecord.objects.filter(queue=self.name)
        if search:
            records = records.filter(Q(name__icontains=search) | Q(task_id__icontains=search))
        if status:
            records = records.filter(status=status.upper())
        # History tables can contain large payloads. List pages need metadata
        # only; load arguments, results and tracebacks on the detail page.
        summaries = records.order_by("-date_created", "-pk").values(
            "queue",
            "task_id",
            "name",
            "status",
            "eta",
            "retries",
            "attempt_count",
            "date_created",
            "date_started",
            "date_done",
        )
        result = Paginator(summaries, 50).get_page(page)
        result.object_list = [{**record, "id": record["task_id"]} for record in result.object_list]
        return TaskListPage(result)

    def get_tasks(self, source="pending", search="", page=1, status=""):
        try:
            if source == "history":
                if not history_enabled():
                    raise ValueError("History tracking is disabled")
                return self._history_tasks(search, page, status)
            if source not in ("pending", "scheduled"):
                raise ValueError("Unknown task source")
            tasks, truncated = self._snapshot(source)
            if search:
                term = search.casefold()
                tasks = [task for task in tasks if term in task["name"].casefold() or term in task["id"].casefold()]
            return TaskListPage(Paginator(tasks, 50).get_page(page), truncated)
        except Exception:
            logger.exception("Unable to read Huey tasks for %s", self.name)
            return TaskListPage(
                Paginator([], 50).get_page(1),
                error=("Tasks could not be inspected. Check the server logs."),
            )

    def _history_detail(self, task_id):
        from .history.models import TaskRecord

        record = TaskRecord.objects.filter(queue=self.name, task_id=task_id).first()
        if record is None:
            return None
        task = stored_task_data(record.as_dict(), queue=self.name, task_name=record.name)
        task["attempts_detail"] = [
            stored_task_data(attempt, queue=self.name, task_name=record.name)
            for attempt in record.attempts.order_by("number").values()
        ]
        return task

    def get_task_detail(self, task_id):
        try:
            if history_enabled():
                task = self._history_detail(task_id)
                if task is not None:
                    return task, ""
            truncated = False
            for source in ("pending", "scheduled"):
                tasks, limited = self._snapshot(source)
                truncated |= limited
                for task in tasks:
                    if task["id"] == task_id:
                        return task, ""
            if self.huey.results:
                try:
                    value = self.huey.result(task_id, blocking=False, preserve=True)
                except TaskException as exc:
                    return {
                        "id": task_id,
                        "status": "UNKNOWN",
                        "status_note": "An error was recorded. This task may still be running or retrying.",
                        "error": task_value(
                            exc.metadata.get("error") or str(exc), field="error", queue=self.name, task_name=""
                        ),
                    }, ""
                if value is not None or self.huey.get_raw(task_id, peek=True) is not EmptyData:
                    return {
                        "id": task_id,
                        "status": "SUCCESS",
                        "result": task_value(value, field="result", queue=self.name, task_name=""),
                    }, ""
            message = "Task not found. It may have completed without retained history or results."
            if truncated:
                message += " The queue snapshot reached the inspection limit."
            return None, message
        except Exception:
            logger.exception("Unable to read Huey task %s in %s", task_id, self.name)
            return None, "Task details are unavailable. Check the server logs."
