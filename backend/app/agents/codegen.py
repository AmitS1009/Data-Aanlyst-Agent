from __future__ import annotations

from app.agents.base import BaseAgent
from app.agents.state import AgentState


class PythonCodeGenerationAgent(BaseAgent):
    name = "python_codegen"

    async def run(self, state: AgentState) -> AgentState:
        dataset_path = "input/dataset.csv"
        question = state["question"].replace('"""', '\\"\\"\\"')
        state["generated_code"] = f'''
import json
import pandas as pd
import plotly.express as px

df = pd.read_csv("{dataset_path}")
result = {{"question": """{question}""", "tables": {{}}, "charts": [], "insights": []}}
numeric = df.select_dtypes(include="number")
result["tables"]["shape"] = {{"rows": int(df.shape[0]), "columns": int(df.shape[1])}}
result["tables"]["missing"] = df.isna().sum().astype(int).to_dict()
if not numeric.empty:
    result["tables"]["describe"] = numeric.describe().fillna(0).to_dict()
    corr = numeric.corr(numeric_only=True).fillna(0)
    result["tables"]["correlation"] = corr.to_dict()
    first_num = numeric.columns[0]
    fig = px.histogram(df, x=first_num, title=f"Distribution of {{first_num}}")
    result["charts"].append(fig.to_html(full_html=False, include_plotlyjs="cdn"))
    result["insights"].append(f"Numeric analysis completed for {{len(numeric.columns)}} numeric columns.")
date_cols = [c for c in df.columns if "date" in c.lower() or "time" in c.lower()]
if date_cols and not numeric.empty:
    date_col = date_cols[0]
    value_col = numeric.columns[0]
    tmp = df.copy()
    tmp[date_col] = pd.to_datetime(tmp[date_col], errors="coerce")
    trend = tmp.dropna(subset=[date_col]).sort_values(date_col).groupby(pd.Grouper(key=date_col, freq="ME"))[value_col].sum().reset_index()
    if len(trend) > 1:
        fig = px.line(trend, x=date_col, y=value_col, title=f"Monthly trend of {{value_col}}")
        result["charts"].append(fig.to_html(full_html=False, include_plotlyjs=False))
        result["insights"].append(f"Trend chart generated for {{value_col}} over {{date_col}}.")
print(json.dumps(result, default=str))
'''
        return state
