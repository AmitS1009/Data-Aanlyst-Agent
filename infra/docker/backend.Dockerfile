FROM python:3.11-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends build-essential curl docker.io && rm -rf /var/lib/apt/lists/*
COPY backend/pyproject.toml /app/pyproject.toml
RUN pip install --no-cache-dir ".[dev]"
COPY backend /app

EXPOSE 8000
