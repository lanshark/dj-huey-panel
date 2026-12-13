# Reference container: keep this stack aligned with the primary CI lane.
FROM python:3.12-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -e '.[dev,redis]' 'Django~=5.2.0' 'huey~=2.6.0'
WORKDIR /app/example_project
