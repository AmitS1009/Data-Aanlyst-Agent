from __future__ import annotations

import asyncio
import json
import shutil
import sys
import tempfile
from pathlib import Path

from app.core.config import settings
from app.observability.metrics import SANDBOX_RUNS
from app.sandbox.policy import validate_python_code
from app.services.storage import LocalStorage, storage


class DockerSandbox:
    async def execute(self, code: str, dataset_uri: str) -> dict:
        validate_python_code(code)
        with tempfile.TemporaryDirectory(prefix="daa-sandbox-") as tmp:
            root = Path(tmp)
            input_dir = root / "input"
            input_dir.mkdir()
            code_path = root / "analysis.py"
            code_path.write_text(code, encoding="utf-8")
            if isinstance(storage, LocalStorage):
                await storage.copy_to_path(dataset_uri, input_dir / "dataset.csv")
            else:
                (input_dir / "dataset.csv").write_bytes(await storage.read_bytes(dataset_uri))
            cmd = [
                "docker",
                "run",
                "--rm",
                "--network",
                "none",
                "--memory",
                settings.sandbox_memory,
                "--cpus",
                settings.sandbox_cpus,
                "--pids-limit",
                "128",
                "--read-only",
                "--tmpfs",
                "/tmp:rw,noexec,nosuid,size=64m",
                "-v",
                f"{root}:/workspace:ro",
                "-w",
                "/workspace",
                settings.sandbox_image,
                "python",
                "/workspace/analysis.py",
            ]
            if shutil.which("docker") is None:
                cmd = [sys.executable, str(code_path)]
            try:
                proc = await asyncio.create_subprocess_exec(
                    *cmd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                    cwd=root,
                )
                stdout, stderr = await asyncio.wait_for(
                    proc.communicate(), timeout=settings.sandbox_timeout_seconds
                )
            except TimeoutError as exc:
                SANDBOX_RUNS.labels(status="timeout").inc()
                raise TimeoutError("Sandbox execution timed out") from exc
            if proc.returncode != 0:
                SANDBOX_RUNS.labels(status="failed").inc()
                return {"status": "failed", "stdout": stdout.decode(), "stderr": stderr.decode()}
            SANDBOX_RUNS.labels(status="succeeded").inc()
            payload = json.loads(stdout.decode().strip().splitlines()[-1])
            return {"status": "succeeded", "stdout": stdout.decode(), "stderr": stderr.decode(), "payload": payload}
