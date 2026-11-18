from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(os.environ.get("GENRE_STUDIO_HOME", Path(__file__).resolve().parents[2])).resolve()
DATA = ROOT / "data"
ARTIFACTS = ROOT / "artifacts"
UPLOADS = DATA / "uploads"
MANIFESTS = DATA / "manifests"
GENRES = ("Electronic", "Experimental", "Folk", "Hip-Hop", "Instrumental", "International", "Pop", "Rock")
SAMPLE_RATE = 32000
CLIP_SECONDS = 30
FEATURE_VERSION = "manual-v1-sr32000-30s"
MAX_UPLOAD_BYTES = 100 * 1024 * 1024


def ensure_directories() -> None:
    for path in (UPLOADS, MANIFESTS, DATA / "raw", DATA / "features", ARTIFACTS / "models", ARTIFACTS / "runs", ARTIFACTS / "jobs", ARTIFACTS / "checkpoints"):
        path.mkdir(parents=True, exist_ok=True)
