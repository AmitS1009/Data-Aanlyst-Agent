from __future__ import annotations

import pytest

from app.sandbox.policy import validate_python_code


def test_allows_common_analysis_imports() -> None:
    validate_python_code("import pandas as pd\nimport plotly.express as px\nprint('ok')")


def test_blocks_dangerous_imports() -> None:
    with pytest.raises(ValueError, match="Import blocked"):
        validate_python_code("import os\nprint(os.listdir('/'))")


def test_blocks_eval() -> None:
    with pytest.raises(ValueError, match="Call blocked"):
        validate_python_code("eval('1 + 1')")
