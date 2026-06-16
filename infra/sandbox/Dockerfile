FROM python:3.11-slim

RUN useradd -m -u 10001 sandbox && \
    pip install --no-cache-dir pandas numpy polars pyarrow openpyxl plotly scipy scikit-learn statsmodels
USER sandbox
WORKDIR /workspace
ENV PYTHONPATH=/workspace PYTHONDONTWRITEBYTECODE=1
