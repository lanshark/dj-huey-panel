from django.urls import path

from . import views

app_name = "dj_huey_panel"

urlpatterns = [
    path("", views.index, name="index"),
    path("workers/", views.workers, name="workers"),
    path("tasks/", views.tasks, name="tasks"),
    path("tasks/<str:task_id>/", views.task_detail, name="task_detail"),
    path("queues/", views.queues, name="queues"),
    path("queues/<path:queue_name>/", views.queue_detail, name="queue_detail"),
    path("periodic/", views.periodic_tasks, name="periodic_tasks"),
    path("configuration/", views.configuration, name="configuration"),
]
