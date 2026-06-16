from __future__ import annotations

import re

import pandas as pd

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^\+?[0-9][0-9\-\s().]{7,}$")
SSN_RE = re.compile(r"^\d{3}-\d{2}-\d{4}$")
SENSITIVE_NAMES = {"email", "phone", "mobile", "ssn", "social", "address", "name", "dob"}


def detect_pii(df: pd.DataFrame, sample_rows: int = 1000) -> dict:
    sample = df.head(sample_rows)
    findings: list[dict] = []
    for column in sample.columns:
        lower = str(column).lower()
        name_hit = any(token in lower for token in SENSITIVE_NAMES)
        values = sample[column].dropna().astype(str).head(250)
        email_hits = sum(bool(EMAIL_RE.match(value)) for value in values)
        phone_hits = sum(bool(PHONE_RE.match(value)) for value in values)
        ssn_hits = sum(bool(SSN_RE.match(value)) for value in values)
        if name_hit or email_hits or phone_hits or ssn_hits:
            findings.append(
                {
                    "column": str(column),
                    "risk": "high" if email_hits or ssn_hits else "medium",
                    "signals": {
                        "name": name_hit,
                        "email_values": email_hits,
                        "phone_values": phone_hits,
                        "ssn_values": ssn_hits,
                    },
                }
            )
    return {"has_pii": bool(findings), "findings": findings}


def mask_sensitive_records(records: list[dict], pii_findings: dict) -> list[dict]:
    sensitive = {item["column"] for item in pii_findings.get("findings", [])}
    masked = []
    for row in records:
        masked.append({key: ("***MASKED***" if key in sensitive else value) for key, value in row.items()})
    return masked
