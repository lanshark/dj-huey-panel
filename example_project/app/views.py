from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from .tasks import failing_task, quick_noop_task, retrying_task, send_email, slow_task


@staff_member_required
def task_launcher(request):
    return render(request, "task_launcher.html")


@staff_member_required
@require_POST
def launch_task(request):
    kind = request.POST.get("task_type", "quick")
    if kind == "quick":
        result = quick_noop_task(request.POST.get("message", "Hello from Huey"))
    elif kind == "slow":
        result = slow_task(2)
    elif kind == "scheduled":
        result = quick_noop_task.schedule(args=("Delayed example",), delay=30)
    elif kind == "failure":
        result = failing_task()
    elif kind == "retry":
        result = retrying_task()
    elif kind == "email":
        result = send_email("example@example.com")
    else:
        return JsonResponse({"error": "Unknown task type"}, status=400)
    return JsonResponse({"task_id": result.id, "queue": "emails" if kind == "email" else "default"})
