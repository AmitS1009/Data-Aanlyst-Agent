from __future__ import annotations

import shutil
from pathlib import Path
from typing import Protocol
from uuid import UUID, uuid4

from fastapi import UploadFile

from app.core.config import settings


class StorageService(Protocol):
    async def save_upload(self, user_id: UUID, upload: UploadFile) -> tuple[str, int]: ...
    async def read_bytes(self, uri: str) -> bytes: ...
    async def write_bytes(self, key: str, content: bytes) -> str: ...


class LocalStorage:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)

    def _path_for_uri(self, uri: str) -> Path:
        if not uri.startswith("local://"):
            raise ValueError("Unsupported URI")
        path = (self.root / uri.removeprefix("local://")).resolve()
        if self.root.resolve() not in path.parents and path != self.root.resolve():
            raise ValueError("Storage path escape blocked")
        return path

    async def save_upload(self, user_id: UUID, upload: UploadFile) -> tuple[str, int]:
        suffix = Path(upload.filename or "dataset").suffix.lower()
        key = f"{user_id}/{uuid4()}{suffix}"
        path = self.root / key
        path.parent.mkdir(parents=True, exist_ok=True)
        size = 0
        with path.open("wb") as target:
            while chunk := await upload.read(1024 * 1024):
                size += len(chunk)
                if size > settings.max_upload_mb * 1024 * 1024:
                    raise ValueError("Upload exceeds configured maximum size")
                target.write(chunk)
        return f"local://{key}", size

    async def read_bytes(self, uri: str) -> bytes:
        return self._path_for_uri(uri).read_bytes()

    async def write_bytes(self, key: str, content: bytes) -> str:
        safe_key = key.strip("/").replace("..", "")
        path = self.root / safe_key
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return f"local://{safe_key}"

    async def copy_to_path(self, uri: str, path: Path) -> None:
        shutil.copyfile(self._path_for_uri(uri), path)


storage: StorageService = LocalStorage(settings.local_storage_path)
