import os
import tempfile
from pathlib import Path


def atomic_write_text(path: Path, text: str) -> None:
    temp_path: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            "w",
            encoding="utf-8",
            dir=path.parent,
            delete=False,
        ) as file:
            temp_path = file.name
            file.write(text)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temp_path, path)
    finally:
        if temp_path is not None:
            temp = Path(temp_path)
            if temp.exists():
                temp.unlink()
