from __future__ import annotations

from uuid import UUID

from jinja2 import Template
from weasyprint import HTML

from app.services.storage import storage

REPORT_TEMPLATE = Template(
    """
<!doctype html>
<html>
<head><meta charset="utf-8"><title>Analysis Report</title></head>
<body>
  <h1>Data Analyst Agents Report</h1>
  <h2>Executive Summary</h2>
  <p>{{ summary }}</p>
  <h2>Data Quality</h2>
  <pre>{{ quality }}</pre>
  <h2>Findings</h2>
  <ul>{% for item in insights %}<li>{{ item }}</li>{% endfor %}</ul>
  <h2>Charts</h2>
  {% for chart in charts %}<div>{{ chart | safe }}</div>{% endfor %}
</body>
</html>
"""
)


async def create_reports(job_id: UUID, result: dict) -> dict[str, str]:
    html = REPORT_TEMPLATE.render(
        summary=result.get("summary", ""),
        quality=result.get("quality_report", {}),
        insights=result.get("insights", []),
        charts=result.get("charts", []),
    )
    html_uri = await storage.write_bytes(f"reports/{job_id}/report.html", html.encode())
    pdf_uri = await storage.write_bytes(
        f"reports/{job_id}/report.pdf", HTML(string=html).write_pdf()
    )
    markdown = f"# Data Analyst Agents Report\n\n{result.get('summary', '')}\n"
    md_uri = await storage.write_bytes(f"reports/{job_id}/report.md", markdown.encode())
    return {"html": html_uri, "pdf": pdf_uri, "markdown": md_uri}
