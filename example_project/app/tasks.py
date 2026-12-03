import time

from django_huey import periodic_task, task
from huey import crontab


@task()
def quick_noop_task(message="Hello from Huey"):
    return {"message": message}


@task()
def slow_task(duration=2):
    time.sleep(duration)
    return f"Slept for {duration} seconds"


@task()
def failing_task():
    raise ValueError("Example failure")


@task(retries=2, retry_delay=10)
def retrying_task():
    raise ValueError("Example failure with two retries")


@task(queue="emails")
def send_email(address):
    return f"Example email sent to {address}"


@periodic_task(crontab(minute="*/5"))
def health_check():
    return "healthy"
