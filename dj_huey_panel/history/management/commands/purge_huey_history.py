from datetime import timedelta

from django.core.management.base import BaseCommand, CommandError
from django.db import connections, router, transaction
from django.db.models import F
from django.utils import timezone

from dj_huey_panel.conf import get_config
from dj_huey_panel.history.models import TaskRecord


class Command(BaseCommand):
    help = "Delete completed Huey history older than the retention period."

    def add_arguments(self, parser):
        parser.add_argument("--days", type=int)
        parser.add_argument("--dry-run", action="store_true")
        parser.add_argument("--batch-size", type=int)

    def handle(self, *args, **options):
        days = options["days"]
        if days is None:
            days = get_config("HISTORY_RETENTION_DAYS")
        if type(days) is not int or days < 1:
            raise CommandError("--days must be a positive integer")
        batch_size = options["batch_size"]
        if batch_size is None:
            batch_size = get_config("HISTORY_PURGE_BATCH_SIZE")
        if type(batch_size) is not int or batch_size < 1:
            raise CommandError("--batch-size must be a positive integer")
        database = router.db_for_write(TaskRecord)
        connection = connections[database]
        if connection.features.max_query_params:
            batch_size = min(batch_size, connection.features.max_query_params - 1)
        records = TaskRecord.objects.using(database).filter(date_done__lt=timezone.now() - timedelta(days=days))
        if options["dry_run"]:
            self.stdout.write(f"Would delete {records.count()} task records.")
            return

        count = 0
        while True:
            candidates = list(records.order_by("date_done", "pk").values_list("pk", flat=True)[:batch_size])
            if not candidates:
                break
            with transaction.atomic(using=database):
                eligible = records.filter(pk__in=candidates).order_by("pk")
                if connection.vendor == "sqlite":
                    # Acquire SQLite's write lock before SELECT to avoid a
                    # deferred transaction upgrade racing with a consumer.
                    eligible.update(date_done=F("date_done"))
                locked = list(eligible.select_for_update().values_list("pk", flat=True))
                if not locked:
                    continue
                _, deleted = TaskRecord.objects.using(database).filter(pk__in=locked).delete()
                batch_count = deleted.get(TaskRecord._meta.label, 0)
                count += batch_count
            if options["verbosity"] > 1:
                self.stdout.write(f"Deleted batch of {batch_count} task records.")
        self.stdout.write(f"Deleted {count} task records.")
