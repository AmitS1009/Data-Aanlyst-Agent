# Architecture

```mermaid
flowchart LR
  UI["Next.js dashboard"] --> API["FastAPI API"]
  API --> DB["PostgreSQL"]
  API --> Redis["Redis"]
  API --> Storage["Local/S3 storage"]
  API --> Queue["Celery queue"]
  Queue --> Worker["Analysis workers"]
  Worker --> Graph["LangGraph workflow"]
  Graph --> Agents["Specialized agents"]
  Agents --> Sandbox["Docker sandbox"]
  Sandbox --> Artifacts["Charts and reports"]
  API --> Metrics["Prometheus metrics"]
  Metrics --> Grafana["Grafana dashboards"]
```

The API is stateless and stores durable workflow state in PostgreSQL. Redis backs Celery and can also be used for short-lived memory/cache. File storage is abstracted behind `StorageService`, with local storage implemented first and an S3-compatible implementation intended behind the same interface.

## Agent Flow

```mermaid
sequenceDiagram
  participant User
  participant API
  participant Queue
  participant Graph
  participant Sandbox
  User->>API: Upload dataset
  API->>API: Validate, profile, detect PII
  User->>API: Ask natural-language question
  API->>Queue: Enqueue analysis job
  Queue->>Graph: Invoke LangGraph
  Graph->>Graph: Ingest -> Clean -> Plan -> Codegen
  Graph->>Sandbox: Execute generated Python
  Sandbox-->>Graph: Tables, logs, charts
  Graph->>Graph: Visualize -> Insights -> Report -> Memory
  Graph-->>API: Persist result
  API-->>User: SSE status and artifacts
```

## Security Controls

- JWT authentication and role-aware dependencies.
- Dataset ownership checks on every API.
- PII detection and preview masking.
- AST validation for generated Python.
- Docker sandbox with no network, read-only mounted input, memory/CPU/PID limits, and timeout.
- Safe SQL tool restricted to read-only `SELECT` queries.
- Prompting contracts that require agents to rely on schema summaries and sampled data rather than full sensitive records.
