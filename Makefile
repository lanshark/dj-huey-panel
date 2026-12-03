PYTHON ?= python
.PHONY: install test build check check_wheel docs docker_up docker_down docker_shell
install:
	$(PYTHON) -m pip install -e '.[dev,redis]'
test:
	$(PYTHON) -m pytest
build:
	$(PYTHON) -m hatch build
check_wheel: build
	$(PYTHON) tools/check_wheel.py dist/*.whl
check:
	$(PYTHON) example_project/manage.py check
	$(PYTHON) example_project/manage.py makemigrations --check --dry-run
docs:
	mkdocs build --strict
docker_up:
	docker compose up --build -d
docker_down:
	docker compose down
docker_shell:
	docker compose exec web sh
