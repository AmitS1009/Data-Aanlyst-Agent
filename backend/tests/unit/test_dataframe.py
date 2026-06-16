from __future__ import annotations

from io import BytesIO

import pandas as pd

from app.services.dataframe import read_dataframe, summarize_dataframe


def test_read_and_summarize_csv() -> None:
    content = b"a,b\n1,x\n2,y\n"
    df = read_dataframe(content, "sample.csv")
    summary = summarize_dataframe(df)
    assert summary["rows"] == 2
    assert summary["columns_count"] == 2
