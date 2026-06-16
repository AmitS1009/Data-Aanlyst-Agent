# Data Analyst Agents - Claude Code Guide

This guide helps Claude Code work effectively with the Data Analyst Agents project.

## Project Overview

Production-oriented multi-agent AI data analysis platform built with:
- **Backend**: FastAPI, LangGraph, PostgreSQL, Redis, Celery
- **Frontend**: Next.js, TypeScript
- **Infrastructure**: Docker, Docker Compose, Kubernetes manifests
- **LLM Support**: OpenAI, Anthropic, Gemini, Groq (added), Ollama

## Development Setup

### Prerequisites
- Docker and Docker Compose
- Python 3.9+
- Node.js 18+
- Git

### Environment Setup

1. Copy environment variables:
   ```bash
   cp .env.example .env
   ```

2. For Groq support (free tier available):
   - Get a free API key from [Groq Console](https://console.groq.com/)
   - Add to `.env`:
     ```
     GROQ_API_KEY=your_groq_api_key_here
     DEFAULT_LLM_PROVIDER=groq
     LLM_MODEL=llama3-8b-8192  # or other Groq-supported models
     ```

3. Install backend dependencies:
   ```bash
   cd backend
   pip install ".[dev]"
   ```

4. Install frontend dependencies:
   ```bash
   cd frontend
   npm install
   ```

### Running the Application

#### Using Docker Compose (Recommended)
```bash
docker compose up --build
```

Services will be available at:
- Frontend: http://localhost:3000
- API docs: http://localhost:8000/docs
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3001

#### Manual Setup
1. Start infrastructure services:
   ```bash
   docker compose up -d postgres redis
   ```

2. Run backend:
   ```bash
   cd backend
   uvicorn app.main:app --reload
   ```

3. Run frontend:
   ```bash
   cd frontend
   npm run dev
   ```

## Key Files and Directories

- `backend/app/services/llm.py` - LLM abstraction layer (includes Groq support)
- `backend/app/core/config.py` - Configuration management
- `frontend/` - Next.js dashboard
- `infra/` - Docker and Kubernetes configurations
- `examples/` - Sample datasets
- `scripts/` - Utility scripts

## Testing

### Backend Tests
```bash
cd backend
pytest
```

### Frontend Tests
```bash
cd frontend
npm test
```

### Linting
```bash
# Backend
cd backend
ruff check .
black --check .
mypy app

# Frontend
cd frontend
npm run lint
```

## Groq Integration Notes

Groq provides fast inference for open-source models. Supported models include:
- `llama3-8b-8192` (Llama 3 8B)
- `llama3-70b-8192` (Llama 3 70B)
- `mixtral-8x7b-32768` (Mixtral 8x7B)
- `gemma-7b-it` (Gemma 7B)

To use Groq:
1. Set `DEFAULT_LLM_PROVIDER=groq` in `.env`
2. Set `GROQ_API_KEY` to your free API key from Groq
3. Optionally adjust `LLM_MODEL` to a Groq-supported model

The project includes a deterministic fallback mode that works without any LLM keys for basic functionality.

## Troubleshooting

- If you encounter port conflicts, stop existing services on ports 3000, 8000, 5432, 6379, 9090, 3001
- For Docker issues, ensure Docker Desktop is running and has sufficient resources
- LLM API errors: Check your API keys and model names in `.env`
- Build failures: Try `docker compose build --no-cache` to force rebuild

## Claude Code Specific Tips

When using Claude Code with this project:
- Use `/bash` to run commands like `docker compose up` or `pytest`
- Use `/read` to examine source code files
- Use `/write` or `/edit` to modify files
- The LLM abstraction layer makes it easy to switch between providers
- Groq integration is designed to be drop-in compatible with OpenAI API

## Getting Started with Analysis

1. Upload a CSV file (try `examples/sales.csv`)
2. Ask questions like:
   - "Find sales trends and create charts"
   - "What are the top 5 products by revenue?"
   - "Show me customer segmentation analysis"
3. The multi-agent workflow will:
   - Ingest and profile your data
   - Generate an analysis plan
   - Execute the analysis using appropriate tools
   - Generate insights and visualizations
   - Produce a downloadable report

Enjoy analyzing your data with AI!