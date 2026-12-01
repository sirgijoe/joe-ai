"""Crash-safe file writes: write to a temp file, then atomically replace."""
from __future__ import annotations

import os
import tempfile
from pathlib import Path


def atomic_write_text(path: Path, text: str) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".tmp_", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        for attempt in range(6):          # Windows: a file open in Excel or a viewer can't be replaced
            try:
                os.replace(tmp, path)
                break
            except PermissionError:
                if attempt == 5:
                    raise PermissionError(f"{path.name} is open in another program (Excel?). "
                                          "Close it and run again.") from None
                import time
                time.sleep(0.5 * (attempt + 1))
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def write_new_text(path: Path, text: str) -> None:
    """Write a file that must not be there yet: FileExistsError instead of replacing one (two
    programs saving under the same name at the same moment can't lose either's work)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "x", encoding="utf-8", newline="\n") as f:
        try:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            f.close()
            try:
                os.unlink(path)
            except OSError:
                pass
            raise


def atomic_append_text(path: Path, text: str) -> None:
    """Append by rewriting the whole file atomically (outputs are small)."""
    path = Path(path)
    old = path.read_text(encoding="utf-8") if path.exists() else ""
    atomic_write_text(path, old + text)
