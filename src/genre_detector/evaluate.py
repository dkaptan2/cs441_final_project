from __future__ import annotations

import hashlib
import json
import uuid
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

from . import audio, library, models
from .config import ARTIFACTS, GENRES, UPLOADS
from .storage import now, read_json, write_json


def digest(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def test_manifest() -> list[dict]:
    records = [record for record in library.all_records() if record.get("split") == "test"]
    manifest, seen = [], set()
    for record in records:
        label = library.final_label(record)
        if label is None or not record.get("artist", "").strip() or not record.get("source", "").strip():
            raise ValueError("Every final-test track needs an artist, source/provenance, and two resolved independent annotations.")
        if record.get("prediction_history"):
            raise ValueError("The final set contains a track that was used for development predictions.")
        if record["checksum"] in seen:
            raise ValueError("The final set contains duplicate audio files.")
        seen.add(record["checksum"])
        manifest.append({"id": record["id"], "filename": record["stored_filename"], "checksum": record["checksum"], "artist": record["artist"].strip().casefold(), "source": record["source"], "label": label, "excerpt_start": record["excerpt_start"]})
    return sorted(manifest, key=lambda row: row["id"])


def freeze(model_ids: list[str]) -> dict:
    if (ARTIFACTS / "evaluation-freeze.json").exists():
        raise ValueError("An evaluation is already frozen. Keep that record unchanged.")
    if len(set(model_ids)) < 2:
        raise ValueError("Select at least two trained models for the final comparison.")
    manifest = test_manifest()
    if set(row["label"] for row in manifest) != set(GENRES):
        raise ValueError("Collect and label final-test songs for all eight genres before freezing.")
    selected = []
    known_artists = set()
    known_audio = set()
    for model_id in model_ids:
        path = models.model_path(model_id)
        split = pd.read_csv(path / "split.csv")
        known_artists.update(split.artist.astype(str).str.strip().str.casefold())
        if "checksum" in split:
            known_audio.update(split.checksum.astype(str))
        selected.append({"id": model_id, "checksum": audio.checksum(path / "model.joblib")})
    if known_artists & set(row["artist"] for row in manifest):
        raise ValueError("A final-test artist also occurs in the models' FMA development data. Choose independent artists.")
    if known_audio & set(row["checksum"] for row in manifest):
        raise ValueError("A final-test recording also occurs in the FMA development data.")
    value = {"created_at": now(), "models": selected, "manifest": manifest, "manifest_digest": digest(manifest), "song_count": len(manifest), "target_count": 160}
    write_json(ARTIFACTS / "evaluation-freeze.json", value)
    return value


def paired_intervals(truth: list[str], first: list[str], second: list[str], artists: list[str], resamples: int = 10000, seed: int = 42) -> dict:
    labels = {label: index for index, label in enumerate(GENRES)}
    actual = np.array([labels[label] for label in truth])
    prediction_a = np.array([labels.get(label, len(GENRES)) for label in first])
    prediction_b = np.array([labels.get(label, len(GENRES)) for label in second])
    groups = [np.flatnonzero(np.array(artists) == artist) for artist in sorted(set(artists))]
    generator = np.random.default_rng(seed)
    differences = []

    def macro_f1(predicted, indices):
        cm = np.bincount(actual[indices] * 9 + predicted[indices], minlength=72).reshape(8, 9)
        tp = np.diag(cm[:, :8])
        denominator = cm.sum(axis=1) + cm[:, :8].sum(axis=0)
        return float(np.divide(2 * tp, denominator, out=np.zeros(8, dtype=float), where=denominator != 0).mean())

    for _ in range(resamples):
        indices = np.concatenate([groups[index] for index in generator.integers(0, len(groups), size=len(groups))])
        difference = float(np.mean(prediction_b[indices] == actual[indices]) - np.mean(prediction_a[indices] == actual[indices]))
        differences.append((difference, macro_f1(prediction_b, indices) - macro_f1(prediction_a, indices)))
    intervals = np.quantile(differences, [0.025, 0.975], axis=0)
    return {"accuracy_difference_95ci": intervals[:, 0].tolist(), "macro_f1_difference_95ci": intervals[:, 1].tolist(), "direction": "second minus first", "resamples": resamples, "resampling_unit": "artist"}


def model_intervals(truth: list[str], predicted: list[str], artists: list[str], resamples: int = 10000, seed: int = 42) -> dict:
    # A model that always fails scores 0, so the paired difference is this model's own score.
    result = paired_intervals(truth, ["Prediction failed"] * len(truth), predicted, artists, resamples, seed)
    return {"accuracy_95ci": result["accuracy_difference_95ci"], "macro_f1_95ci": result["macro_f1_difference_95ci"]}


def evaluate(progress=lambda message, fraction: None) -> dict:
    frozen = read_json(ARTIFACTS / "evaluation-freeze.json")
    if frozen is None:
        raise ValueError("Freeze the models and final-test manifest first.")
    if digest(test_manifest()) != frozen["manifest_digest"]:
        raise ValueError("The test manifest changed after freezing.")
    for model in frozen["models"]:
        if audio.checksum(models.model_path(model["id"]) / "model.joblib") != model["checksum"]:
            raise ValueError("A frozen model artifact changed.")
    rows = frozen["manifest"]
    predictions = {model["id"]: [] for model in frozen["models"]}
    failures = []
    for index, row in enumerate(rows):
        progress(f"Evaluating song {index + 1}/{len(rows)}", 0.9 * index / len(rows))
        path = UPLOADS / row["filename"]
        if audio.checksum(path) != row["checksum"]:
            raise ValueError("A frozen audio file changed.")
        try:
            signal, _, _ = audio.load_excerpt(path, row["excerpt_start"])
        except Exception as error:
            for model_id in predictions:
                predictions[model_id].append({"genre": "Prediction failed", "error": str(error)})
            failures.append({"song_id": row["id"], "error": str(error)})
            continue
        vectors = {}
        for model_id in predictions:
            try:
                predictions[model_id].append(models.predict_signal(signal, model_id, vectors))
            except Exception as error:
                predictions[model_id].append({"genre": "Prediction failed", "error": str(error)})
                failures.append({"song_id": row["id"], "model_id": model_id, "error": str(error)})
    truth = [row["label"] for row in rows]
    artists = [row["artist"] for row in rows]
    genres = {model_id: [item["genre"] for item in output] for model_id, output in predictions.items()}
    progress("Computing artist-bootstrap intervals", 0.95)
    scores = {model_id: {**models.metrics(truth, predicted), **model_intervals(truth, predicted, artists)} for model_id, predicted in genres.items()}
    pairwise = []
    for first, second in combinations(genres, 2):
        pair = paired_intervals(truth, genres[first], genres[second], artists)
        pair.update(first_model=first, second_model=second)
        pairwise.append(pair)
    comparison = pairwise[0]
    result = {"id": str(uuid.uuid4()), "created_at": now(), "split": "external_test", "manifest": rows, "metrics": scores, "predictions": predictions, "comparison": comparison, "pairwise": pairwise, "failures": failures, "frozen_at": frozen["created_at"]}
    write_json(ARTIFACTS / "runs" / f"{result['id']}.json", result)
    progress("Final evaluation saved", 1)
    return result
