"""Download verified FMA archives. Standard library only; interrupted downloads resume."""
from __future__ import annotations

import argparse
import hashlib
import json
import time
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVES = {
    "metadata": ("fma_metadata.zip", "f0df49ffe5f2a6008d7dc83c6915b31835dfe733"),
    "small": ("fma_small.zip", "ade154f733639d52e35e32f5593efe5be76c6d70"),
}


def download(which: str):
    filename, expected_hash = ARCHIVES[which]
    target = ROOT / "data" / "raw"
    target.mkdir(parents=True, exist_ok=True)
    archive = target / filename
    partial = archive.with_suffix(".zip.part")
    if not archive.exists():
        offset = partial.stat().st_size if partial.exists() else 0
        request = urllib.request.Request("https://os.unil.cloud.switch.ch/fma/" + filename, headers={"Range": f"bytes={offset}-"} if offset else {})
        with urllib.request.urlopen(request, timeout=90) as response:
            resumed = response.status == 206 and offset > 0
            if not resumed:
                offset = 0
            total = int(response.headers.get("Content-Length", 0)) + offset
            last = time.monotonic()
            started, initial = last, offset
            with partial.open("ab" if resumed else "wb") as stream:
                while block := response.read(1024 * 1024):
                    stream.write(block)
                    offset += len(block)
                    if time.monotonic() - last >= 10:
                        elapsed = time.monotonic() - started
                        print(json.dumps({"archive": which, "percent": round(offset / total * 100, 1), "MB_per_second": round((offset - initial) / elapsed / 1e6, 2)}), flush=True)
                        last = time.monotonic()
        partial.replace(archive)
    digest = hashlib.sha1()
    with archive.open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            digest.update(block)
    if digest.hexdigest() != expected_hash:
        raise ValueError(f"Checksum mismatch for {filename}; archive was not extracted. Remove the invalid archive and retry.")
    marker = target / (filename + ".extracted")
    if not marker.exists():
        print(f"Verified {filename}; extracting.", flush=True)
        with zipfile.ZipFile(archive) as bundle:
            for member in bundle.infolist():
                if member.filename.startswith("__MACOSX/") or member.filename.endswith(".DS_Store"):
                    continue
                destination = (target / member.filename).resolve()
                if not destination.is_relative_to(target.resolve()):
                    raise ValueError("Unsafe archive member")
                bundle.extract(member, target)
        marker.write_text(expected_hash, encoding="utf-8")
    print(f"Ready: {target / filename.removesuffix('.zip')}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", choices=["all", *ARCHIVES], default="all", nargs="?")
    args = parser.parse_args()
    for item in ARCHIVES if args.archive == "all" else [args.archive]:
        download(item)
