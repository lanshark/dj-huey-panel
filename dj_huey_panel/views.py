from functools import wraps
from urllib.parse import urlencode

from django.contrib import admin, messages
from django.contrib.admin.views.decorators import staff_member_required
from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.shortcuts import render
from django.urls import reverse

from .access import has_panel_access
from .backends import get_backend
from .conf import get_config, get_css_context, history_enabled
from .history.health import read_recording_health
from .payloads import display_task_data
from .queues import default_queue_name, get_queue, queue_names

NAVIGATION = (
    ("index", "Overview"),
    ("queues", "Queues"),
    ("tasks", "Tasks"),
    ("periodic_tasks", "Periodic Tasks"),
    ("workers", "Consumers"),
    ("configuration", "Configuration"),
)


def panel_view(tab, title):
    def decorate(view):
        @staff_member_required
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            if not has_panel_access(request.user):
                raise PermissionDenied
            name = request.GET.get("queue", default_queue_name())
            if name not in queue_names():
                raise Http404("Unknown Huey queue")
            backend = get_backend(name)
            active_tab = {"queue_detail": "queues", "task_detail": "tasks"}.get(tab, tab)
            context = admin.site.each_context(request)
            context.update(get_css_context())
            context.update(
                title=title,
                current_tab=active_tab,
                navigation=[
                    {"label": label, "url": reverse(f"dj_huey_panel:{name}"), "active": name == active_tab}
                    for name, label in NAVIGATION
                ],
                queue_name=name,
                queue_names=queue_names(),
                queue_query=urlencode({"queue": name}),
                history_enabled=history_enabled(),
            )
            context.update(view(request, backend, *args, **kwargs))
            health = next(
                (row["history_health"] for row in context.get("queues", []) if row["name"] == context["queue_name"]),
                None,
            )
            context["history_health"] = (
                health if health is not None else read_recording_health(get_queue(context["queue_name"]))
            )
            if "tasks" in context:
                context["tasks"] = [display_task_data(task, queue=context["queue_name"]) for task in context["tasks"]]
                context["page"].object_list = context["tasks"]
            if context.get("task") is not None:
                context["task"] = display_task_data(context["task"], queue=context["queue_name"])
            return render(request, f"admin/dj_huey_panel/{tab}.html", context)

        return wrapped

    return decorate


@panel_view("index", "DJ Huey Panel — Overview")
def index(request, backend):
    return {
        "config": backend.configuration(),
        "summary": backend.summary(),
        "registered_tasks": backend.registered_tasks(),
    }


@panel_view("workers", "DJ Huey Panel — Consumers")
def workers(request, backend):
    return {"consumer_settings": backend.consumers()}


@panel_view("tasks", "DJ Huey Panel — Tasks")
def tasks(request, backend):
    sources = ["pending", "scheduled"]
    if history_enabled():
        sources.append("history")
    source = request.GET.get("source", "pending")
    if source not in sources:
        raise Http404("Task source is unavailable")
    search = request.GET.get("search", "").strip()
    status = request.GET.get("status", "") if source == "history" else ""
    result = backend.get_tasks(source, search, request.GET.get("page", 1), status)
    if result.error:
        messages.warning(request, result.error)
    query = {"queue": backend.name, "source": source, "search": search, "status": status}
    page = result.page
    return {
        "tasks": page.object_list,
        "page": page,
        "source": source,
        "sources": sources,
        "search": search,
        "status": status,
        "truncated": result.truncated,
        "inspection_limit": get_config("INSPECTION_LIMIT"),
        "previous_query": urlencode({**query, "page": page.previous_page_number()}) if page.has_previous() else "",
        "next_query": urlencode({**query, "page": page.next_page_number()}) if page.has_next() else "",
    }


@panel_view("task_detail", "DJ Huey Panel — Task Details")
def task_detail(request, backend, task_id):
    task, error = backend.get_task_detail(task_id)
    return {"task": task, "task_error": error}


@panel_view("queues", "DJ Huey Panel — Queues")
def queues(request, backend):
    rows = []
    for name in queue_names():
        queue = get_backend(name)
        rows.append(
            {
                "name": name,
                "storage": queue.configuration()["Storage class"],
                **queue.summary(),
                "history_health": read_recording_health(get_queue(name)),
            }
        )
    return {"queues": rows}


@panel_view("queue_detail", "DJ Huey Panel — Queue Details")
def queue_detail(request, backend, queue_name):
    if queue_name not in queue_names():
        raise Http404("Unknown Huey queue")
    backend = get_backend(queue_name)
    return {
        "queue_name": queue_name,
        "queue_query": urlencode({"queue": queue_name}),
        "config": backend.configuration(),
        "summary": backend.summary(),
    }


@panel_view("periodic_tasks", "DJ Huey Panel — Periodic Tasks")
def periodic_tasks(request, backend):
    return {"periodic_tasks": backend.periodic_tasks()}


@panel_view("configuration", "DJ Huey Panel — Configuration")
def configuration(request, backend):
    return {
        "config": backend.configuration(),
        "consumer_settings": backend.consumers(),
        "panel_settings": {
            key: get_config(key)
            for key in (
                "INSPECTION_LIMIT",
                "TRACK_TASKS",
                "HISTORY_STORE_PAYLOADS",
                "PAYLOAD_MAX_LENGTH",
                "HISTORY_RETENTION_DAYS",
                "HISTORY_PURGE_BATCH_SIZE",
            )
        },
    }
