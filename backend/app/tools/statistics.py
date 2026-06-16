from __future__ import annotations

import pandas as pd
from scipy import stats


def correlation(df: pd.DataFrame) -> dict:
    return df.select_dtypes(include="number").corr(numeric_only=True).fillna(0).to_dict()


def t_test(a: pd.Series, b: pd.Series) -> dict:
    statistic, p_value = stats.ttest_ind(a.dropna(), b.dropna(), equal_var=False)
    return {"statistic": float(statistic), "p_value": float(p_value)}
