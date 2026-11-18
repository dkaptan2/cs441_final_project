from __future__ import annotations

import json
import os
import tempfile
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

LOCK = threading.RLock()


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def read_json(path: Path, default=None):
    # Windows readers must close their handles before a concurrent atomic replace.
    with LOCK:
        if not path.exists():
            return default
        with path.open(encoding="utf-8") as stream:
            return json.load(stream)


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with LOCK:
        descriptor, temporary = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
                json.dump(value, stream, indent=2, allow_nan=False)
            for attempt in range(8):
                try:
                    os.replace(temporary, path)
                    break
                except PermissionError:
                    # Antivirus/indexing can briefly hold a file even after our
                    # own readers close it. Preserve the old JSON while retrying.
                    if attempt == 7:
                        raise
                    time.sleep(min(0.02 * (2 ** attempt), 0.5))
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)
