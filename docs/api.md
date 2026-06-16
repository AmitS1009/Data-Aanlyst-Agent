# API

Base path: `/api/v1`

## Auth

- `POST /auth/signup`
- `POST /auth/login`
- `POST /auth/refresh`

## Datasets

- `POST /datasets` multipart upload for CSV, XLSX, JSON, and Parquet.
- `GET /datasets` lists owned datasets.
- `GET /datasets/{dataset_id}/preview` returns masked preview rows.
- `DELETE /datasets/{dataset_id}` deletes metadata.

## Analysis

- `POST /analysis` creates an analysis job.
- `GET /analysis/{job_id}` retrieves current status/result.
- `GET /analysis/{job_id}/stream?token=...` streams status via SSE.

## Reports

- `GET /reports/{job_id}/html`
- `GET /reports/{job_id}/pdf`
- `GET /reports/{job_id}/markdown`
