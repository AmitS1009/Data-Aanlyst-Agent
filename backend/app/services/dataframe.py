from __future__ import annotations

from io import BytesIO
from pathlib import Path

import pandas as pd

SUPPORTED_EXTENSIONS = {".csv", ".xlsx", ".json", ".parquet"}


def read_dataframe(content: bytes, filename: str) -> pd.DataFrame:
    ext = Path(filename).suffix.lower()
    buffer = BytesIO(content)
    if ext == ".csv":
        return pd.read_csv(buffer)
    if ext == ".xlsx":
        return pd.read_excel(buffer)
    if ext == ".json":
        return pd.read_json(buffer)
    if ext == ".parquet":
        return pd.read_parquet(buffer)
    raise ValueError(f"Unsupported dataset type: {ext}")


def summarize_dataframe(df: pd.DataFrame, sample_rows: int = 20) -> dict:
    columns = []
    for name, dtype in df.dtypes.items():
        series = df[name]
        columns.append(
            {
                "name": str(name),
                "dtype": str(dtype),
                "missing": int(series.isna().sum()),
                "missing_pct": float(series.isna().mean()),
                "unique": int(series.nunique(dropna=True)),
                "sample_values": [str(v) for v in series.dropna().head(5).tolist()],
            }
        )
    return {
        "rows": int(len(df)),
        "columns_count": int(len(df.columns)),
        "columns": columns,
        "sample": df.head(sample_rows).where(pd.notna(df), None).to_dict(orient="records"),
    }


def profile_dataframe(df: pd.DataFrame) -> dict:
    duplicates = int(df.duplicated().sum())
    numeric = df.select_dtypes(include="number")
    return {
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "duplicate_rows": duplicates,
        "missing_cells": int(df.isna().sum().sum()),
        "missing_pct": float(df.isna().sum().sum() / max(df.size, 1)),
        "numeric_describe": numeric.describe().fillna(0).to_dict() if not numeric.empty else {},
    }


def smart_sample(df: pd.DataFrame, max_rows: int = 200) -> pd.DataFrame:
    if len(df) <= max_rows:
        return df
    return df.sample(max_rows, random_state=42).sort_index()
