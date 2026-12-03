from datetime import timedelta
from io import StringIO
from unittest.mock import patch

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db.models.query import QuerySet
from django.utils import timezone

from dj_huey_panel.history.models import TaskAttempt, TaskRecord

pytestmark = pytest.mark.django_db


def test_purge_batches_records_and_cascades_without_overcounting():
    old = timezone.now() - timedelta(days=10)
    for i in range(5):
        record = TaskRecord.objects.create(queue="default", task_id=str(i), name="old", status="SUCCESS", date_done=old)
        TaskAttempt.objects.create(record=record, number=1, status="SUCCESS", date_started=old, date_done=old)
    live = TaskRecord.objects.create(queue="default", task_id="live", name="live", status="STARTED")
    recent = TaskRecord.objects.create(
        queue="default", task_id="recent", name="recent", status="SUCCESS", date_done=timezone.now()
    )
    output = StringIO()
    call_command("purge_huey_history", days=7, batch_size=2, verbosity=2, stdout=output)
    assert output.getvalue().count("Deleted batch of 2 task records.") == 2
    assert "Deleted batch of 1 task records." in output.getvalue()
    assert output.getvalue().endswith("Deleted 5 task records.\n")
    assert set(TaskRecord.objects.values_list("pk", flat=True)) == {live.pk, recent.pk}
    assert not TaskAttempt.objects.exists()


def test_dry_run_uses_retention_and_batch_defaults_without_mutating(settings):
    settings.DJ_HUEY_PANEL_SETTINGS = {"HISTORY_RETENTION_DAYS": 3, "HISTORY_PURGE_BATCH_SIZE": 1}
    TaskRecord.objects.create(queue="default", task_id="old", name="old", date_done=timezone.now() - timedelta(days=4))
    output = StringIO()
    call_command("purge_huey_history", dry_run=True, stdout=output)
    assert output.getvalue() == "Would delete 1 task records.\n"
    assert TaskRecord.objects.count() == 1
    call_command("purge_huey_history", stdout=StringIO())
    assert TaskRecord.objects.count() == 0


@pytest.mark.parametrize("size", [0, -1])
def test_invalid_batch_size_is_rejected(size):
    with pytest.raises(CommandError, match="positive integer"):
        call_command("purge_huey_history", batch_size=size)


@pytest.mark.parametrize("days", [0, -1])
def test_invalid_retention_cannot_delete_history(days):
    record = TaskRecord.objects.create(
        queue="default", task_id="retained", name="task", date_done=timezone.now() - timedelta(days=10)
    )
    with pytest.raises(CommandError, match="positive integer"):
        call_command("purge_huey_history", days=days)
    assert TaskRecord.objects.filter(pk=record.pk).exists()


def test_cleanup_rechecks_a_record_that_resumes_after_selection():
    record = TaskRecord.objects.create(
        queue="default", task_id="resumed", name="old", status="SUCCESS", date_done=timezone.now() - timedelta(days=10)
    )
    original = QuerySet.select_for_update

    def resume_before_lock(query, *args, **kwargs):
        TaskRecord.objects.filter(pk=record.pk).update(status="STARTED", date_done=None)
        return original(query, *args, **kwargs)

    with patch.object(QuerySet, "select_for_update", resume_before_lock):
        call_command("purge_huey_history", batch_size=1, stdout=StringIO())
    record.refresh_from_db()
    assert record.status == "STARTED" and record.date_done is None
