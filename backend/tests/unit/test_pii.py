from __future__ import annotations

import pandas as pd

from app.services.pii import detect_pii, mask_sensitive_records


def test_detects_and_masks_email() -> None:
    df = pd.DataFrame({"email": ["a@example.com"], "revenue": [10]})
    findings = detect_pii(df)
    assert findings["has_pii"] is True
    assert mask_sensitive_records([{"email": "a@example.com", "revenue": 10}], findings)[0]["email"] == "***MASKED***"
