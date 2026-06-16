from __future__ import annotations

import re

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

SAFE_SELECT_RE = re.compile(r"^\s*select\b", re.IGNORECASE)
BLOCKED_SQL = re.compile(r"\b(insert|update|delete|drop|alter|truncate|copy|grant|revoke)\b", re.IGNORECASE)


async def safe_query(session: AsyncSession, query: str, limit: int = 500) -> list[dict]:
    if not SAFE_SELECT_RE.match(query) or BLOCKED_SQL.search(query):
        raise ValueError("Only read-only SELECT queries are allowed")
    bounded = f"SELECT * FROM ({query}) AS safe_query LIMIT :limit"
    result = await session.execute(text(bounded), {"limit": limit})
    return [dict(row._mapping) for row in result.fetchall()]
