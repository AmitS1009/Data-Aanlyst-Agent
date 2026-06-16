from __future__ import annotations

import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import accuracy_score, mean_absolute_error
from sklearn.model_selection import train_test_split


def train_auto_model(df: pd.DataFrame, target: str) -> dict:
    data = pd.get_dummies(df.dropna(subset=[target]), drop_first=True)
    y = data[target]
    x = data.drop(columns=[target])
    x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.2, random_state=42)
    if y.nunique() <= 20 and str(y.dtype) in {"object", "category", "bool"}:
        model = RandomForestClassifier(random_state=42)
        model.fit(x_train, y_train)
        score = accuracy_score(y_test, model.predict(x_test))
        metric = "accuracy"
    else:
        model = RandomForestRegressor(random_state=42)
        model.fit(x_train, y_train)
        score = mean_absolute_error(y_test, model.predict(x_test))
        metric = "mae"
    importances = dict(zip(x.columns, model.feature_importances_, strict=False))
    return {"metric": metric, "score": float(score), "feature_importance": importances}


def detect_anomalies(df: pd.DataFrame) -> dict:
    numeric = df.select_dtypes(include="number").dropna()
    if numeric.empty:
        return {"indices": []}
    model = IsolationForest(contamination="auto", random_state=42)
    labels = model.fit_predict(numeric)
    return {"indices": numeric.index[labels == -1].tolist()}
