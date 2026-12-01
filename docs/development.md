# Development

```sh
python -m pip install -e '.[dev,redis]'
python -m pytest
python example_project/manage.py check
python example_project/manage.py makemigrations --check --dry-run
python -m build
python tools/check_wheel.py dist/*.whl
mkdocs build --strict
```

The example defaults to SQLite for Django and Huey. From `example_project/`, run
`migrate`, `createsuperuser`, and `runserver`, then start two separate consumers:
`python manage.py djangohuey --queue default` and
`python manage.py djangohuey --queue emails`.

The staff-only launcher is at `/tasks/`. It creates success, delayed, failed,
retrying, and email-queue tasks. The panel is at `/admin/dj-huey-panel/`.
Set `HUEY_REDIS_URL` to switch the example queues to Redis. Docker Compose
provides Redis and the web/consumer processes, with consumers waiting for the web
server's post-migration health check. Redis is the only separate service required.

Unit tests execute real MemoryHuey tasks. The process test uses isolated SQLite
files to verify signals in separate Django application and consumer processes.

## Redis and PostgreSQL integration tests

```sh
python -m pip install -e '.[dev,integration]'
export HUEY_PANEL_TEST_REDIS_URL=redis://localhost:6379/0
export HUEY_PANEL_TEST_POSTGRES_DSN=postgresql://postgres:postgres@localhost:5432/postgres
python -m pytest tests/test_services.py --run-service-tests -v
```

Use isolated test services. The tests create and drop uniquely named PostgreSQL
databases, so the test role needs database creation permission. Redis data uses
unique queue namespaces; the tests never flush the Redis database. Coverage
includes regular and priority Redis queues, scheduling, preserved results, retries,
and overlapping executions writing PostgreSQL history from separate consumers.

Service tests are skipped in a normal test run. With `--run-service-tests`, missing
endpoints or unavailable services fail the run. CI runs them in a dedicated job
with Redis 7 and PostgreSQL 16.

## Installed wheel and release checks

`tools/check_wheel.py` creates clean virtual environments outside the repository,
installs the wheel through pip, and checks native Huey without the optional
`django-huey` package and named queues with that extra. It first checks that the
wheel contains only `dj_huey_panel` and distribution metadata. Documentation,
tests, examples, and release tools remain available in the source archive.
It then verifies migrations, permissions, redaction, recording health, history
cleanup, Admin pages, templates, and collected static files.
An optional `--django 'Django~=4.2.0'` argument constrains the installed Django
version. `--release-tag v0.1.0` also validates the artifact's version against a tag.

The reusable checks workflow is shared by pushes, pull requests, and releases.
Release jobs check out the exact release commit; publishing downloads the same
distributions that passed all checks, rather than rebuilding them. Configure
PyPI Trusted Publishing and the repository's `pypi` environment before releasing.
