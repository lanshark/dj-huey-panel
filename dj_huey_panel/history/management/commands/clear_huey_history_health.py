from django.core.management.base import BaseCommand, CommandError

from dj_huey_panel.history.health import HEALTH_KEY
from dj_huey_panel.queues import get_queue


class Command(BaseCommand):
    help = "Acknowledge the last history recording failure for one queue."

    def add_arguments(self, parser):
        parser.add_argument("--queue", required=True)

    def handle(self, *args, **options):
        try:
            huey = get_queue(options["queue"])
        except KeyError:
            raise CommandError("Unknown Huey queue") from None
        try:
            huey.delete(HEALTH_KEY)
        except Exception:
            raise CommandError("Unable to clear recording health. Check queue storage connectivity.") from None
        self.stdout.write(f"Cleared history recording failure marker for {options['queue']}.")
