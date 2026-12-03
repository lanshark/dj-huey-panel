import pytest

from dj_huey_panel.queues import get_queue, queue_names


def pytest_addoption(parser):
    parser.addoption("--run-service-tests", action="store_true", help="Run Redis/PostgreSQL integration tests")


def pytest_collection_modifyitems(config, items):
    if config.getoption("--run-service-tests"):
        return
    skip = pytest.mark.skip(reason="Use --run-service-tests with isolated Redis/PostgreSQL services")
    for item in items:
        if "integration" in item.keywords:
            item.add_marker(skip)


@pytest.fixture(autouse=True)
def reset_queues():
    queues = [get_queue(name) for name in queue_names()]
    registries = [(dict(huey._registry._registry), list(huey._registry._periodic_tasks)) for huey in queues]
    for huey in queues:
        huey.flush()
    yield
    for huey, (tasks, periodic) in zip(queues, registries):
        huey.flush()
        huey._registry._registry = tasks
        huey._registry._periodic_tasks = periodic


@pytest.fixture
def huey():
    return get_queue("default")


@pytest.fixture
def staff_client(client, django_user_model):
    user = django_user_model.objects.create_user("staff", is_staff=True)
    client.force_login(user)
    return client
