from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from airi.storage.atomic import atomic_write_text


class JSONStore:
    def __init__(self, base_dir: Path) -> None:
        self.base_dir = base_dir

    def read_json(self, relative_path: str | Path, default: Any = None) -> Any:
        path = self._resolve(relative_path)
        if not path.exists():
            return default
        try:
            with path.open("r", encoding="utf-8") as file:
                return json.load(file)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON file: {path}") from exc

    def write_json(self, relative_path: str | Path, data: Any) -> Path:
        path = self._resolve(relative_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        atomic_write_text(
            path,
            json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        )
        return path

    def exists(self, relative_path: str | Path) -> bool:
        return self._resolve(relative_path).exists()

    def delete(self, relative_path: str | Path) -> bool:
        path = self._resolve(relative_path)
        if not path.exists():
            return False
        path.unlink()
        return True

    def _resolve(self, relative_path: str | Path) -> Path:
        path = Path(relative_path)
        if path.is_absolute() or ".." in path.parts:
            raise ValueError(f"Unsafe relative path: {relative_path}")
        return self.base_dir / path
