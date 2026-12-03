import time

from django_huey import task


@task()
def add(a, b):
    return a + b


@task(queue="emails")
def email(message):
    return message.upper()


@task()
def delayed_add(a, b):
    time.sleep(0.05)
    return a + b


@task(queue="emails")
def delayed_email(message):
    time.sleep(0.05)
    return message.upper()


@task(retries=1, context=True)
def retry_once(value, task=None):
    if task.retries:
        raise ValueError("first attempt failed")
    return value
