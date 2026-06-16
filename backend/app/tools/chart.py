from __future__ import annotations

import pandas as pd
import plotly.express as px


def chart_html(df: pd.DataFrame, kind: str, x: str, y: str | None = None) -> str:
    if kind == "line" and y:
        fig = px.line(df, x=x, y=y)
    elif kind == "bar" and y:
        fig = px.bar(df, x=x, y=y)
    else:
        fig = px.histogram(df, x=x)
    return fig.to_html(full_html=False, include_plotlyjs="cdn")
