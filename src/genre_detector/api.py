from __future__ import annotations

import csv
import io
import json
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import audio, data, evaluate, features, jobs, library, models
from .config import ARTIFACTS, GENRES, MAX_UPLOAD_BYTES, ROOT, UPLOADS, ensure_directories
from .storage import LOCK, now, read_json, write_json


@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_directories()
    jobs.mark_interrupted()
    yield


app = FastAPI(title="Genre Studio", version="0.1.0", lifespan=lifespan)


@app.exception_handler(ValueError)
def value_error(request, error):
    return JSONResponse(status_code=400, content={"detail": str(error)})


class AnalyzeRequest(BaseModel):
    start: float | None = Field(default=None, ge=0)


class PredictRequest(BaseModel):
    model_ids: list[str] = Field(min_length=1, max_length=8)


class TrackDetails(BaseModel):
    title: str | None = Field(default=None, max_length=200)
    artist: str | None = Field(default=None, max_length=200)
    source: str | None = Field(default=None, max_length=2000)
    rights: str | None = Field(default=None, max_length=2000)
    split: Literal["demo", "pilot", "test"] | None = None
    adjudicated_label: str | None = None


class AnnotationRequest(BaseModel):
    annotator: Literal["deniz", "alp"]
    genre: str
    notes: str = Field(default="", max_length=4000)


class TrainRequest(BaseModel):
    kind: Literal["knn", "manual_mlp", "embedding_mlp"] = "knn"
    limit_per_class: int = Field(default=100, ge=0, le=1000)
    neighbors: int = Field(default=5, ge=1, le=51)
    hidden_units: Literal[64, 128, 256] = 128
    epochs: int = Field(default=60, ge=5, le=100)
    seed: int = Field(default=42, ge=0, le=100000)


def public_track(record: dict) -> dict:
    return {**record, "audio_url": f"/api/audio/{record['id']}/file", "spectrogram_url": f"/api/audio/{record['id']}/spectrogram"}


def analyze_record(record: dict, start: float | None = None) -> dict:
    signal, offset, info = audio.load_excerpt(UPLOADS / record["stored_filename"], start)
    vector, summary = features.handcrafted(signal)
    record.update(info, excerpt_start=offset, waveform=audio.waveform(signal), features=summary)
    png = features.spectrogram_png(signal)
    (UPLOADS / f"{record['id']}.png").write_bytes(png)
    library.save_record(record)
    return public_track(record)


@app.get("/api/status")
def status():
    return {"version": "0.1.0", "genres": GENRES, "models": models.list_models(), "dataset": data.data_status(), "embeddings_ready": features.embedding_available(), "freeze": read_json(ARTIFACTS / "evaluation-freeze.json"), "jobs": jobs.list_jobs()[:5], "track_count": len(library.all_records())}


@app.post("/api/audio")
def upload(file: UploadFile = File(...)):
    ensure_directories()
    filename = Path(file.filename or "audio").name
    extension = Path(filename).suffix.lower()
    if extension not in (".wav", ".mp3", ".flac"):
        raise ValueError("Choose a WAV, MP3, or FLAC file.")
    song_id = str(uuid.uuid4())
    path = UPLOADS / f"{song_id}{extension}"
    try:
        size = 0
        with path.open("wb") as stream:
            while block := file.file.read(1024 * 1024):
                size += len(block)
                if size > MAX_UPLOAD_BYTES:
                    raise ValueError("Choose an audio file smaller than 100 MB.")
                stream.write(block)
        digest = audio.checksum(path)
        duplicate = next((record for record in library.all_records() if record["checksum"] == digest), None)
        if duplicate:
            path.unlink()
            return public_track(duplicate)
        record = {"id": song_id, "filename": filename, "stored_filename": path.name, "title": Path(filename).stem, "artist": "", "source": "", "rights": "", "checksum": digest, "created_at": now(), "split": "demo", "annotations": {}, "prediction_history": []}
        return analyze_record(record)
    except Exception:
        path.unlink(missing_ok=True)
        raise


@app.get("/api/audio/{song_id}/file")
def serve_audio(song_id: str):
    record = library.get_record(song_id)
    return FileResponse(UPLOADS / record["stored_filename"], filename=record["filename"], content_disposition_type="inline")


@app.get("/api/audio/{song_id}/spectrogram")
def serve_spectrogram(song_id: str):
    library.get_record(song_id)
    return FileResponse(UPLOADS / f"{song_id}.png", media_type="image/png")


@app.post("/api/audio/{song_id}/analyze")
def analyze(song_id: str, request: AnalyzeRequest):
    record = library.get_record(song_id)
    library.editable(record)
    record.setdefault("history", []).append({"time": now(), "action": "excerpt_changed", "previous_start": record["excerpt_start"], "previous_annotations": record.get("annotations", {}), "previous_adjudication": record.get("adjudicated_label")})
    record["annotations"] = {}
    record.pop("adjudicated_label", None)
    return analyze_record(record, request.start)


@app.post("/api/audio/{song_id}/predict")
def predict(song_id: str, request: PredictRequest):
    for model_id in request.model_ids:
        models.model_path(model_id)
    with LOCK:
        record = library.get_record(song_id)
        if record["split"] == "test":
            raise ValueError("Final-test tracks are reserved for the frozen evaluation. Use a demo or pilot song here.")
        record.setdefault("prediction_history", []).append({"time": now(), "model_ids": request.model_ids, "excerpt_start": record["excerpt_start"]})
        library.save_record(record)
    signal, _, _ = audio.load_excerpt(UPLOADS / record["stored_filename"], record["excerpt_start"])
    vectors = {}
    output = [models.predict_signal(signal, model_id, vectors) for model_id in request.model_ids]
    return {"song_id": song_id, "excerpt_start": record["excerpt_start"], "predictions": output}


@app.get("/api/library")
def get_library(annotator: Literal["deniz", "alp"] = "deniz"):
    return [public_track(library.visible_record(record, annotator)) for record in library.all_records()]


@app.patch("/api/library/{song_id}")
def update_track(song_id: str, request: TrackDetails):
    return public_track(library.update_record(song_id, request.model_dump(exclude_none=True)))


@app.post("/api/library/{song_id}/annotate")
def annotate(song_id: str, request: AnnotationRequest):
    return public_track(library.annotate(song_id, **request.model_dump()))


@app.get("/api/library/export")
def export_library():
    rows = library.all_records()
    output = io.StringIO()
    columns = ["id", "title", "artist", "source", "rights", "checksum", "split", "excerpt_start", "deniz_label", "alp_label", "final_label"]
    writer = csv.DictWriter(output, fieldnames=columns)
    writer.writeheader()
    for row in rows:
        writer.writerow({**{key: row.get(key, "") for key in columns[:8]}, "excerpt_start": row["excerpt_start"], "deniz_label": row.get("annotations", {}).get("deniz", {}).get("genre", ""), "alp_label": row.get("annotations", {}).get("alp", {}).get("genre", ""), "final_label": library.final_label(row) or ""})
    return Response(output.getvalue(), media_type="text/csv", headers={"Content-Disposition": 'attachment; filename="song-manifest.csv"'})


@app.get("/api/library/export-json")
def export_annotation_history():
    return Response(json.dumps(library.all_records(), indent=2), media_type="application/json", headers={"Content-Disposition": 'attachment; filename="annotation-history.json"'})


@app.post("/api/train")
def train(request: TrainRequest):
    if not data.data_status()["audio_ready"]:
        raise ValueError("FMA audio is not ready. Complete the data download first.")
    if request.kind == "embedding_mlp" and not features.embedding_available():
        raise ValueError("Install the optional PANNs dependencies and checkpoint first.")
    return jobs.submit(models.KINDS[request.kind], models.train, **request.model_dump())


@app.get("/api/jobs")
def get_jobs():
    return jobs.list_jobs()


@app.get("/api/models/{model_id}/predictions")
def export_validation(model_id: str):
    return FileResponse(models.model_path(model_id) / "validation-predictions.json", media_type="application/json", filename="validation-predictions.json")


@app.post("/api/evaluation/freeze")
def freeze(request: PredictRequest):
    return evaluate.freeze(request.model_ids)


@app.post("/api/evaluation/run")
def run_evaluation():
    if read_json(ARTIFACTS / "evaluation-freeze.json") is None:
        raise ValueError("Freeze the models and test manifest first.")
    return jobs.submit("Final external evaluation", evaluate.evaluate)


@app.get("/api/evaluation/results")
def results():
    return sorted([read_json(path) for path in (ARTIFACTS / "runs").glob("*.json")], key=lambda row: row["created_at"], reverse=True)


@app.get("/api/evaluation/export/{run_id}")
def export_evaluation(run_id: str):
    if any(character not in "0123456789abcdef-" for character in run_id):
        raise HTTPException(404, "Evaluation not found")
    path = ARTIFACTS / "runs" / f"{run_id}.json"
    if not path.exists():
        raise HTTPException(404, "Evaluation not found")
    return FileResponse(path, media_type="application/json", filename="external-test-results.json")


@app.get("/api/models/{model_id}/figure")
def export_figure(model_id: str):
    import numpy as np
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    metadata = read_json(models.model_path(model_id) / "metadata.json")
    figure = Figure(figsize=(10, 8), dpi=160)
    canvas = FigureCanvasAgg(figure)
    axis = figure.add_subplot(111)
    matrix = np.array(metadata["metrics"]["confusion_matrix"])
    axis.imshow(matrix, cmap="Purples")
    axis.set_xticks(range(8), GENRES, rotation=45, ha="right")
    axis.set_yticks(range(8), GENRES)
    axis.set_xlabel("Predicted genre")
    axis.set_ylabel("True genre")
    axis.set_title(metadata["name"] + " - FMA artist-disjoint validation")
    for i in range(8):
        for j in range(8):
            axis.text(j, i, str(matrix[i, j]), ha="center", va="center", color="white" if matrix[i, j] > matrix.max() / 2 else "black")
    figure.tight_layout()
    output = io.BytesIO()
    canvas.print_png(output)
    return Response(output.getvalue(), media_type="image/png", headers={"Content-Disposition": 'attachment; filename="validation-confusion-matrix.png"'})


@app.get("/api/guide")
def guide():
    return {"text": (ROOT / "docs" / "user-guide.md").read_text(encoding="utf-8")}


web = ROOT / "web" / "dist"
if web.exists():
    app.mount("/", StaticFiles(directory=web, html=True), name="web")
else:
    @app.get("/")
    def root():
        return {"message": "Build the interface with npm.cmd --prefix web run build, then restart Genre Studio.", "api_docs": "/docs"}
