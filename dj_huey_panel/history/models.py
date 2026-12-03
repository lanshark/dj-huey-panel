from django.db import models


class TaskRecord(models.Model):
    queue = models.CharField(max_length=255)
    task_id = models.CharField(max_length=255)
    name = models.TextField()
    status = models.CharField(max_length=32, default="PENDING", db_index=True)
    args = models.TextField(blank=True)
    kwargs = models.TextField(blank=True)
    result = models.TextField(blank=True)
    error = models.TextField(blank=True)
    traceback = models.TextField(blank=True)
    eta = models.DateTimeField(null=True, blank=True)
    retries = models.IntegerField(default=0)
    attempt_count = models.PositiveIntegerField(default=0)
    date_created = models.DateTimeField(auto_now_add=True, db_index=True)
    date_started = models.DateTimeField(null=True, blank=True)
    date_done = models.DateTimeField(null=True, blank=True, db_index=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=("queue", "task_id"), name="huey_panel_queue_task_unique")]
        indexes = [
            models.Index(fields=("queue", "-date_created", "-id"), name="huey_hist_queue_recent"),
            models.Index(fields=("queue", "status", "-date_created", "-id"), name="huey_hist_queue_state_recent"),
        ]

    def as_dict(self):
        data = {field.name: getattr(self, field.name) for field in self._meta.fields}
        data["id"] = self.task_id
        return data


class TaskAttempt(models.Model):
    record = models.ForeignKey(TaskRecord, on_delete=models.CASCADE, related_name="attempts")
    number = models.PositiveIntegerField()
    status = models.CharField(max_length=32, default="STARTED")
    result = models.TextField(blank=True)
    error = models.TextField(blank=True)
    date_started = models.DateTimeField()
    date_done = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=("record", "number"), name="huey_panel_attempt_unique")]
