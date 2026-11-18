from __future__ import annotations

import copy
import hashlib
import time
import uuid
import warnings
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import joblib
import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from . import audio, features
from .config import ARTIFACTS, DATA, FEATURE_VERSION, GENRES, ensure_directories
from .data import prepare_fma
from .storage import now, read_json, write_json

KINDS = {"knn": "KNN · acoustic features", "manual_mlp": "MLP · acoustic features", "embedding_mlp": "MLP · pretrained audio"}


def list_models() -> list[dict]:
    return sorted([read_json(path) for path in (ARTIFACTS / "models").glob("*/metadata.json")], key=lambda value: value["created_at"], reverse=True)


def model_path(model_id: str) -> Path:
    if not model_id or any(character not in "0123456789abcdef-" for character in model_id):
        raise ValueError("Unknown model")
    path = ARTIFACTS / "models" / model_id
    if not (path / "model.joblib").exists():
        raise ValueError("This model is not available.")
    return path


def cached_features(path: Path, representation: str) -> tuple[np.ndarray, str]:
    digest = audio.checksum(path)
    extractor = "panns-cnn14-541141fa2ee191a88f24a3219fff024e-mean3" if representation == "panns" else FEATURE_VERSION
    key = hashlib.sha256(f"{digest}:{extractor}:{representation}:center".encode()).hexdigest()
    cache = DATA / "features" / f"{key}.npy"
    if cache.exists():
        return np.load(cache, allow_pickle=False), digest
    signal, _, _ = audio.load_excerpt(path)
    vector = features.pretrained(signal) if representation == "panns" else features.handcrafted(signal)[0]
    temporary = cache.with_name(f"{cache.stem}.{uuid.uuid4().hex}.tmp")
    with temporary.open("wb") as stream:
        np.save(stream, vector, allow_pickle=False)
    temporary.replace(cache)
    return vector, digest


def metrics(truth, prediction) -> dict:
    matrix_labels = list(GENRES) + (["Prediction failed"] if "Prediction failed" in prediction else [])
    return {"accuracy": float(accuracy_score(truth, prediction)), "macro_f1": float(f1_score(truth, prediction, labels=list(GENRES), average="macro", zero_division=0)), "confusion_matrix": confusion_matrix(truth, prediction, labels=matrix_labels).tolist(), "matrix_labels": matrix_labels, "per_class": classification_report(truth, prediction, labels=list(GENRES), output_dict=True, zero_division=0), "count": len(truth)}


def train(kind: str = "knn", limit_per_class: int = 100, neighbors: int = 5, hidden_units: int = 128, epochs: int = 60, seed: int = 42, progress=lambda message, fraction: None) -> dict:
    ensure_directories()
    if kind not in KINDS:
        raise ValueError("Unknown classifier")
    representation = "panns" if kind == "embedding_mlp" else "manual"
    # Model initialization seeds must not change the shared development split.
    frame = prepare_fma(limit_per_class, 42)
    vectors, accepted, failures, checksums = [], [], [], []
    if representation == "panns":
        # Fail early for incompatible/missing encoder setup instead of skipping every song.
        cached_features(Path(frame.iloc[0].path), representation)
    with threadpool_limits(limits=1 if representation == "manual" else 4), ThreadPoolExecutor(max_workers=3 if representation == "manual" else 1) as pool:
        pending = {pool.submit(cached_features, Path(row.path), representation): (index, row.song_id) for index, row in enumerate(frame.itertuples())}
        for completed, future in enumerate(as_completed(pending), 1):
            index, song_id = pending[future]
            try:
                vector, digest = future.result()
                vectors.append(vector)
                accepted.append(index)
                checksums.append(digest)
            except (ValueError, RuntimeError, OSError) as error:
                failures.append({"song_id": song_id, "error": str(error)})
            progress(f"Extracting {representation} features · {completed}/{len(frame)}", 0.85 * completed / len(frame))
    if len(accepted) < 40:
        raise ValueError("Too few valid recordings. Check the download and extraction logs.")
    frame = frame.iloc[accepted].reset_index(drop=True)
    matrix = np.stack(vectors)
    frame["checksum"] = checksums
    # Make deduplication deterministic regardless of parallel extraction order.
    order = np.argsort(frame.song_id.to_numpy())
    frame, matrix = frame.iloc[order].reset_index(drop=True), matrix[order]
    duplicate = frame.duplicated("checksum", keep="first").to_numpy()
    failures.extend({"song_id": row.song_id, "error": "Exact duplicate recording excluded"} for row in frame[duplicate].itertuples())
    frame, matrix = frame[~duplicate].reset_index(drop=True), matrix[~duplicate]
    labels = frame.genre.to_numpy()
    training = frame.split.eq("train").to_numpy()
    validation = ~training
    if set(labels[training]) != set(GENRES) or set(labels[validation]) != set(GENRES):
        raise ValueError("Every genre must remain present in both train and validation after processing.")
    scaler = StandardScaler().fit(matrix[training])
    train_x, val_x = scaler.transform(matrix[training]), scaler.transform(matrix[validation])
    started = time.perf_counter()
    history = []
    if kind == "knn":
        classifier = KNeighborsClassifier(n_neighbors=min(neighbors, int(training.sum())), weights="distance", n_jobs=2)
        classifier.fit(train_x, labels[training])
        progress("Evaluating KNN on held-out artists", 0.95)
    else:
        classifier = MLPClassifier(hidden_layer_sizes=(hidden_units,), activation="relu", solver="adam", alpha=0.0001, batch_size=min(64, int(training.sum())), learning_rate_init=0.001, max_iter=1, random_state=seed)
        best, best_score, stale = None, -1.0, 0
        with threadpool_limits(limits=2), warnings.catch_warnings():
            warnings.simplefilter("ignore", ConvergenceWarning)
            for epoch in range(epochs):
                classifier.partial_fit(train_x, labels[training], classes=np.array(GENRES))
                score = float(f1_score(labels[validation], classifier.predict(val_x), labels=list(GENRES), average="macro", zero_division=0))
                history.append({"epoch": epoch + 1, "loss": float(classifier.loss_), "macro_f1": score})
                progress(f"Training epoch {epoch + 1} · validation macro F1 {score:.3f}", 0.85 + 0.12 * (epoch + 1) / epochs)
                if score > best_score + 1e-5:
                    best, best_score, stale = copy.deepcopy(classifier), score, 0
                else:
                    stale += 1
                if stale >= 10:
                    break
        classifier = best
    pipeline = Pipeline([("scale", scaler), ("classifier", classifier)])
    predicted = pipeline.predict(matrix[validation])
    result = metrics(labels[validation], predicted)
    model_id = str(uuid.uuid4())
    destination = ARTIFACTS / "models" / model_id
    destination.mkdir(parents=True)
    joblib.dump({"pipeline": pipeline, "representation": representation, "feature_version": FEATURE_VERSION, "genres": GENRES}, destination / "model.joblib")
    metadata = {"id": model_id, "name": KINDS[kind], "kind": kind, "representation": representation, "created_at": now(), "feature_version": FEATURE_VERSION, "seed": seed, "train_count": int(training.sum()), "validation_count": int(validation.sum()), "feature_count": int(matrix.shape[1]), "training_seconds": round(time.perf_counter() - started, 2), "metrics": result, "history": history, "excluded": failures, "config": {"limit_per_class": limit_per_class, "neighbors": neighbors, "hidden_units": hidden_units, "epochs": epochs}, "data_source": "FMA-small", "split_method": "StratifiedGroupKFold; artist disjoint"}
    write_json(destination / "metadata.json", metadata)
    frame.to_csv(destination / "split.csv", index=False)
    probabilities = pipeline.predict_proba(matrix[validation])
    write_json(destination / "validation-predictions.json", [{"song_id": row.song_id, "artist_id": row.artist_id, "truth": row.genre, "prediction": str(predicted[index]), "scores": {str(label): float(value) for label, value in zip(pipeline.classes_, probabilities[index])}} for index, row in enumerate(frame[validation].itertuples())])
    progress("Model saved and ready to use", 1.0)
    return metadata


def predict_signal(signal: np.ndarray, model_id: str, vectors: dict | None = None) -> dict:
    folder = model_path(model_id)
    bundle = joblib.load(folder / "model.joblib")
    if bundle["feature_version"] != FEATURE_VERSION:
        raise ValueError("This model uses an incompatible audio pipeline; retrain it.")
    vectors = {} if vectors is None else vectors
    representation = bundle["representation"]
    started = time.perf_counter()
    if representation not in vectors:
        vectors[representation] = features.pretrained(signal) if representation == "panns" else features.handcrafted(signal)[0]
    pipeline = bundle["pipeline"]
    scores = pipeline.predict_proba(vectors[representation][None, :])[0]
    ranked = sorted([{"genre": str(label), "score": float(score)} for label, score in zip(pipeline.classes_, scores)], key=lambda row: row["score"], reverse=True)
    return {"model_id": model_id, "model_name": read_json(folder / "metadata.json")["name"], "genre": ranked[0]["genre"], "scores": ranked, "milliseconds": round((time.perf_counter() - started) * 1000), "scores_calibrated": False}
