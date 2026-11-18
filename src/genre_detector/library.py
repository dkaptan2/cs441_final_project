from __future__ import annotations

from .config import ARTIFACTS, GENRES, MANIFESTS
from .storage import LOCK, now, read_json, write_json

PATH = MANIFESTS / "library.json"
ANNOTATORS = ("deniz", "alp")


def all_records() -> list[dict]:
    return read_json(PATH, [])


def get_record(song_id: str) -> dict:
    record = next((row for row in all_records() if row["id"] == song_id), None)
    if record is None:
        raise ValueError("Track not found")
    return record


def save_record(record: dict) -> dict:
    with LOCK:
        records = all_records()
        index = next((i for i, row in enumerate(records) if row["id"] == record["id"]), None)
        if index is None:
            records.append(record)
        else:
            records[index] = record
        write_json(PATH, records)
    return record


def final_label(record: dict) -> str | None:
    annotations = record.get("annotations", {})
    if not all(person in annotations for person in ANNOTATORS):
        return None
    labels = [annotations[person]["genre"] for person in ANNOTATORS]
    return labels[0] if labels[0] == labels[1] else record.get("adjudicated_label")


def editable(record: dict):
    if record.get("split") == "test" and (ARTIFACTS / "evaluation-freeze.json").exists():
        raise ValueError("This final-test manifest is frozen. Its records cannot be changed.")


def update_record(song_id: str, changes: dict) -> dict:
    with LOCK:
        record = get_record(song_id)
        editable(record)
        if changes.get("split") == "test":
            if record.get("prediction_history"):
                raise ValueError("This song has already been used for predictions. Keep it as demo/pilot data and choose an unseen test song.")
            if (ARTIFACTS / "evaluation-freeze.json").exists():
                raise ValueError("The final-test manifest is already frozen.")
        if changes.get("adjudicated_label"):
            if len(record.get("annotations", {})) < 2:
                raise ValueError("Both independent annotations are needed before adjudication.")
            if changes["adjudicated_label"] not in GENRES:
                raise ValueError("Choose one of the eight supported genres.")
        previous = {key: record.get(key) for key in changes}
        record.update(changes)
        record.setdefault("history", []).append({"time": now(), "action": "details_updated", "changes": changes, "previous": previous})
        return save_record(record)


def annotate(song_id: str, annotator: str, genre: str, notes: str) -> dict:
    if annotator not in ANNOTATORS or genre not in GENRES:
        raise ValueError("Choose a valid annotator and genre.")
    with LOCK:
        record = get_record(song_id)
        editable(record)
        if record.get("split") == "demo":
            raise ValueError("Choose pilot or final-test collection before annotating.")
        previous = record.get("annotations", {}).get(annotator)
        record.setdefault("annotations", {})[annotator] = {"genre": genre, "notes": notes, "time": now()}
        record.pop("adjudicated_label", None)
        record.setdefault("history", []).append({"time": now(), "action": "annotated", "annotator": annotator, "genre": genre, "notes": notes, "previous": previous})
        return save_record(record)


def visible_record(record: dict, annotator: str) -> dict:
    output = dict(record)
    annotations = record.get("annotations", {})
    output["annotation_count"] = len(annotations)
    output["final_label"] = final_label(record)
    if annotator not in annotations:
        output["annotations"] = {}
        output["final_label"] = None
        output.pop("adjudicated_label", None)
    return output
