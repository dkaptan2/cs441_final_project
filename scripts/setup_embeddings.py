"""Fetch the official PANNs checkpoint and verify its published Zenodo checksum."""
import hashlib
import urllib.request
from pathlib import Path

root = Path(__file__).resolve().parents[1]
destination = root / "artifacts/checkpoints/Cnn14.pth"
expected = "541141fa2ee191a88f24a3219fff024e"
destination.parent.mkdir(parents=True, exist_ok=True)
# The upstream wrapper expects this small AudioSet vocabulary in its user cache.
# Fetch it with Python because the package's automatic wget call is not portable.
labels_path = Path.home() / "panns_data/class_labels_indices.csv"
if not labels_path.exists():
    labels_path.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen("https://storage.googleapis.com/us_audioset/youtube_corpus/v1/csv/class_labels_indices.csv", timeout=60) as response:
        labels = response.read()
    if not labels.startswith(b"index,mid,display_name") or len(labels.splitlines()) != 528:
        raise ValueError("Unexpected AudioSet class-label file.")
    labels_path.write_bytes(labels)
if not destination.exists():
    partial = destination.with_suffix(".part")
    request = urllib.request.Request("https://zenodo.org/api/records/3987831/files/Cnn14_mAP=0.431.pth/content")
    with urllib.request.urlopen(request, timeout=90) as response, partial.open("wb") as stream:
        downloaded = 0
        while block := response.read(1024 * 1024):
            stream.write(block)
            downloaded += len(block)
            if downloaded % (32 * 1024 * 1024) == 0:
                print(f"Downloaded {downloaded // (1024 * 1024)} MiB", flush=True)
    partial.replace(destination)
digest = hashlib.md5()
with destination.open("rb") as stream:
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        digest.update(block)
if digest.hexdigest() != expected:
    raise ValueError("The PANNs checkpoint failed verification. Do not use it; download it again.")
print(f"Verified official PANNs Cnn14 checkpoint: {destination}")
