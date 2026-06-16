# Data Analyst Agents

Production-oriented multi-agent AI data analysis platform built with FastAPI, Next.js, LangGraph, PostgreSQL, Redis, Celery, Docker, Prometheus, Grafana, and Kubernetes manifests.

## Quick Start

Build the sandbox image first:

```bash
docker build -t data-analyst-sandbox:latest -f infra/sandbox/Dockerfile .
```

Run the stack:

```bash
docker compose up --build
```

Open:

- Frontend: http://localhost:3000
- API docs: http://localhost:8000/docs
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3001

Use `examples/sales.csv` for the first upload, then ask: “Find sales trends and create charts”.

## What Is Implemented

- JWT auth with roles in the user model.
- Dataset upload for CSV, XLSX, JSON, and Parquet.
- Schema inference, data profiling, PII detection, and preview masking.
- LangGraph multi-agent workflow with checkpointing.
- LLM abstraction for OpenAI, Anthropic, Gemini, and Ollama.
- Secure generated-code validation and Docker sandbox execution.
- Plotly charts and HTML/PDF/Markdown reports.
- Celery queue with Redis broker.
- SQLAlchemy models and Alembic migration.
- Structured logs, OpenTelemetry setup, Prometheus metrics, and Grafana dashboard.
- Next.js dashboard with upload, chat, live SSE status, charts, reports foundation, and dark mode.
- Docker Compose, Kubernetes manifests, GitHub Actions CI, Ruff, Black, mypy, Pytest, and pre-commit.

## Development

Backend:

```bash
cd backend
pip install ".[dev]"
ruff check .
black --check .
mypy app
pytest
```

Frontend:

```bash
cd frontend
npm install
npm run typecheck
npm run dev
```

## Environment

Copy `.env.example` and set provider keys as needed. Without LLM keys, deterministic fallback mode still runs the workflow and labels the LLM-generated insight accordingly.

## Deployment Notes

The Kubernetes manifests in `infra/k8s` are deployable starting points. For production, replace bundled Postgres/Redis with managed services, store secrets in a real secret manager, use S3-compatible storage, run sandbox workloads on isolated worker nodes, and enforce network policies.
