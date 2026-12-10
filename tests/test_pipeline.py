import io

import joblib
import numpy as np
import pandas as pd
import pytest
import soundfile as sf
from fastapi.testclient import TestClient
from sklearn.neighbors import KNeighborsClassifier
from sklearn.dummy import DummyClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from genre_detector import audio, config, data, evaluate, features, library, models
from genre_detector.api import app


def wav_bytes(seconds=30, silent=False):
    rate = 16000
    times = np.arange(rate * seconds) / rate
    signal = np.zeros_like(times) if silent else 0.2 * np.sin(2 * np.pi * 440 * times) * (0.6 + 0.4 * np.sin(2 * np.pi * 2 * times) ** 2)
    stream = io.BytesIO()
    sf.write(stream, signal, rate, format="WAV")
    return stream.getvalue()


def test_audio_rejects_short_and_silent_files(tmp_path):
    short = tmp_path / "short.wav"
    short.write_bytes(wav_bytes(2))
    with pytest.raises(audio.AudioError, match="30 seconds"):
        audio.load_excerpt(short)
    silent = tmp_path / "silent.wav"
    silent.write_bytes(wav_bytes(silent=True))
    with pytest.raises(audio.AudioError, match="silent"):
        audio.load_excerpt(silent)


def test_upload_analysis_and_annotation_workflow():
    with TestClient(app) as client:
        result = client.post("/api/audio", files={"file": ("synthetic-engineering-test.wav", wav_bytes(), "audio/wav")})
        assert result.status_code == 200, result.text
        track = result.json()
        assert len(track["waveform"]) == 180
        assert track["features"]["feature_count"] > 100
        assert client.get(track["audio_url"]).status_code == 200
        assert client.get(track["spectrogram_url"]).headers["content-type"] == "image/png"
        assert client.post("/api/audio", files={"file": ("duplicate.wav", wav_bytes(), "audio/wav")}).json()["id"] == track["id"]
        path = f"/api/library/{track['id']}"
        assert client.patch(path, json={"split": "test", "artist": "Test artist", "source": "Synthetic engineering fixture, not project test data"}).status_code == 200
        assert client.post(path + "/annotate", json={"annotator": "deniz", "genre": "Rock"}).status_code == 200
        hidden = client.get("/api/library?annotator=alp").json()[0]
        assert hidden["annotations"] == {}
        assert hidden["final_label"] is None
        assert client.post(path + "/annotate", json={"annotator": "alp", "genre": "Electronic"}).status_code == 200
        assert library.final_label(library.get_record(track["id"])) is None
        assert client.patch(path, json={"adjudicated_label": "Electronic"}).status_code == 200
        assert library.final_label(library.get_record(track["id"])) == "Electronic"
        exported = client.get("/api/library/export")
        assert "deniz_label,alp_label,final_label" in exported.text


def test_prediction_history_protects_final_test():
    record = {"id": "example", "split": "pilot", "prediction_history": [{"model_ids": ["example"]}], "annotations": {}}
    library.save_record(record)
    with pytest.raises(ValueError, match="already been used"):
        library.update_record("example", {"split": "test"})


def test_annotation_edits_preserve_original_independent_labels():
    library.save_record({"id": "example", "split": "pilot", "annotations": {}})
    library.annotate("example", "deniz", "Rock", "Initial independent choice")
    library.annotate("example", "deniz", "Pop", "Reconsidered during the pilot")
    record = library.get_record("example")
    assert record["annotations"]["deniz"]["genre"] == "Pop"
    assert [event["genre"] for event in record["history"]] == ["Rock", "Pop"]
    assert record["history"][-1]["previous"]["notes"] == "Initial independent choice"


def test_fma_split_preserves_artists_and_all_genres(tmp_path):
    root = data.DATA / "raw"
    (root / "fma_metadata").mkdir(parents=True)
    (root / "fma_small.zip.extracted").write_text("engineering test")
    columns = pd.MultiIndex.from_tuples([("set", "subset"), ("track", "genre_top"), ("artist", "id"), ("artist", "name"), ("track", "title")])
    rows = []
    for genre_index, genre in enumerate(config.GENRES):
        for artist in range(10):
            for song in range(2):
                rows.append(["small", genre, 100 + genre_index * 10 + artist, f"artist-{genre_index}-{artist}", f"song-{song}"])
    table = pd.DataFrame(rows, columns=columns, index=range(1, len(rows) + 1))
    table.to_csv(root / "fma_metadata/tracks.csv")
    for index in table.index:
        identifier = f"{index:06d}"
        path = root / "fma_small" / identifier[:3] / f"{identifier}.mp3"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
    split = data.prepare_fma()
    train, validation = split[split.split == "train"], split[split.split == "validation"]
    assert not set(train.artist_id) & set(validation.artist_id)
    assert set(train.genre) == set(validation.genre) == set(config.GENRES)
    pd.testing.assert_frame_equal(split, data.prepare_fma())


def test_saved_model_prediction_matches_direct_pipeline(tmp_path):
    signal = np.sin(np.arange(30 * config.SAMPLE_RATE) * 2 * np.pi * 220 / config.SAMPLE_RATE).astype(np.float32) * 0.1
    vector, _ = features.handcrafted(signal)
    training = np.stack([vector + i for i in range(8)])
    pipeline = Pipeline([("scale", StandardScaler()), ("classifier", KNeighborsClassifier(n_neighbors=1))]).fit(training, config.GENRES)
    model_id = "00000000-0000-0000-0000-000000000001"
    folder = config.ARTIFACTS / "models" / model_id
    folder.mkdir()
    joblib.dump({"pipeline": pipeline, "representation": "manual", "feature_version": config.FEATURE_VERSION}, folder / "model.joblib")
    from genre_detector.storage import write_json
    write_json(folder / "metadata.json", {"name": "Engineering test model"})
    result = models.predict_signal(signal, model_id)
    assert result["genre"] == pipeline.predict(vector[None, :])[0]
    assert np.isclose(sum(row["score"] for row in result["scores"]), 1)


def test_failures_stay_in_evaluation_denominator():
    result = models.metrics(["Rock", "Pop"], ["Rock", "Prediction failed"])
    assert result["count"] == 2
    assert result["accuracy"] == 0.5
    assert np.sum(result["confusion_matrix"]) == 2


def test_paired_intervals_use_same_artist_samples():
    truth = ["Rock", "Pop", "Folk", "Electronic"]
    comparison = evaluate.paired_intervals(truth, truth, truth, ["a", "a", "b", "c"], resamples=100)
    assert comparison["accuracy_difference_95ci"] == [0, 0]
    assert comparison["macro_f1_difference_95ci"] == [0, 0]
    assert comparison["resampling_unit"] == "artist"


def test_progress_writes_survive_transient_windows_lock(tmp_path, monkeypatch):
    from genre_detector import storage
    target = tmp_path / "progress.json"
    storage.write_json(target, {"progress": 0})
    original_replace = storage.os.replace
    attempts = []

    def temporarily_locked(source, destination):
        attempts.append(1)
        if len(attempts) < 3:
            raise PermissionError("A reader is briefly holding the destination")
        return original_replace(source, destination)

    monkeypatch.setattr(storage.os, "replace", temporarily_locked)
    monkeypatch.setattr(storage.time, "sleep", lambda _: None)
    storage.write_json(target, {"progress": 1})
    assert storage.read_json(target) == {"progress": 1}
    assert len(attempts) == 3


def test_concurrent_progress_readers_never_see_partial_json(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    from genre_detector import storage
    target = tmp_path / "progress.json"
    storage.write_json(target, {"progress": 0})

    def writer():
        for step in range(50):
            storage.write_json(target, {"progress": step})

    def reader():
        for _ in range(150):
            value = storage.read_json(target)
            assert isinstance(value["progress"], int)

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(writer), pool.submit(reader)]
        for future in futures:
            future.result()


def frozen_fixture(monkeypatch):
    """Artificial engineering records; never included in project data or results."""
    from genre_detector.storage import write_json
    model_ids = [f"00000000-0000-0000-0000-{index:012d}" for index in (1, 2)]
    pipeline = Pipeline([("scale", StandardScaler()), ("classifier", DummyClassifier(strategy="prior"))]).fit(np.zeros((8, 133)), config.GENRES)
    for model_id in model_ids:
        folder = config.ARTIFACTS / "models" / model_id
        folder.mkdir()
        joblib.dump({"pipeline": pipeline, "representation": "manual", "feature_version": config.FEATURE_VERSION}, folder / "model.joblib")
        write_json(folder / "metadata.json", {"name": "Artificial engineering model"})
        pd.DataFrame({"artist": ["development-only artist"]}).to_csv(folder / "split.csv", index=False)
    for index, genre in enumerate(config.GENRES):
        path = config.UPLOADS / f"engineering-{index}.wav"
        # A distinct file checksum for each artificial fixture.
        values = np.sin(np.arange(30 * 8000) * (index + 1) / 100) * 0.1
        sf.write(path, values, 8000)
        library.save_record({"id": str(index), "stored_filename": path.name, "split": "test", "artist": f"engineering artist {index // 2}", "source": "Synthetic engineering fixture, not project evaluation", "checksum": audio.checksum(path), "excerpt_start": 0, "prediction_history": [], "annotations": {person: {"genre": genre} for person in library.ANNOTATORS}})
    monkeypatch.setattr(features, "handcrafted", lambda _: (np.zeros(133), {}))
    return model_ids


def test_frozen_evaluation_runs_and_rejects_later_label_edits(monkeypatch):
    model_ids = frozen_fixture(monkeypatch)
    frozen = evaluate.freeze(model_ids)
    assert frozen["song_count"] == 8
    with pytest.raises(ValueError, match="frozen"):
        library.annotate("0", "deniz", "Rock", "Must not change a frozen label")
    result = evaluate.evaluate()
    assert all(metric["count"] == 8 for metric in result["metrics"].values())
    assert all(metric["accuracy"] == 0.125 for metric in result["metrics"].values())
    assert all(len(metric["accuracy_95ci"]) == 2 for metric in result["metrics"].values())
    assert result["comparison"]["accuracy_difference_95ci"] == [0, 0]
    assert len(result["pairwise"]) == 1
    assert (config.ARTIFACTS / "runs" / f"{result['id']}.json").exists()


def test_frozen_evaluation_rejects_changed_model_artifact(monkeypatch):
    model_ids = frozen_fixture(monkeypatch)
    evaluate.freeze(model_ids)
    (config.ARTIFACTS / "models" / model_ids[0] / "model.joblib").write_bytes(b"changed engineering artifact")
    with pytest.raises(ValueError, match="model artifact changed"):
        evaluate.evaluate()


def test_batch_import_labeling_and_agreement(tmp_path):
    from genre_detector import batch
    songs = tmp_path / "songs.csv"
    pd.DataFrame({"id": ["S001", "S002"], "genre_group": ["Rock", "Pop"], "collector": ["Alp", "Deniz"], "artist": ["Artist one", "Artist two"], "title": ["Song one", "Song two"]}).to_csv(songs, index=False)
    folder = tmp_path / "downloads"
    folder.mkdir()
    times = np.arange(16000 * 31) / 16000
    for name, frequency in (("S001 Artist one - Song one.wav", 220), ("s002.wav", 330), ("untitled.wav", 440)):
        sf.write(folder / name, 0.2 * np.sin(2 * np.pi * frequency * times), 16000)
    result = batch.import_songs(folder, songs_csv=songs)
    assert result["added"] == ["S001", "S002"]
    assert len(result["skipped"]) == 1
    assert batch.import_songs(folder, songs_csv=songs)["added"] == []
    record = batch.test_records()["S002"]
    assert (record["title"], record["artist"], record["split"]) == ("S002 Song two", "Artist two", "test")
    excerpts = tmp_path / "excerpts"
    assert batch.export_excerpts(excerpts) == 2
    assert (excerpts / "S001.mp3").exists()
    assert list(pd.read_csv(excerpts / "labels-template.csv").song) == ["S001", "S002"]
    pd.DataFrame({"song": ["S001"], "genre": ["Jazz"]}).to_csv(tmp_path / "bad.csv", index=False)
    with pytest.raises(ValueError, match="Nothing was imported"):
        batch.import_labels(tmp_path / "bad.csv", "alp")
    pd.DataFrame({"song": ["S001", "S002"], "genre": ["Rock", "Pop"]}).to_csv(tmp_path / "deniz.csv", index=False)
    pd.DataFrame({"song": ["S001", "s002"], "genre": ["rock", "electronic"], "notes": ["", "synth hook"]}).to_csv(tmp_path / "alp.csv", index=False)
    (tmp_path / "deniz.csv").write_bytes("song,genre,notes\r\nS001,Rock,it\u2019s loud\r\nS002,Pop,\r\n".encode("cp1252"))
    assert batch.import_labels(tmp_path / "deniz.csv", "deniz") == 2
    batch.import_labels(tmp_path / "alp.csv", "alp")
    summary = batch.agreement()
    assert (summary["labeled_by_both"], summary["percent_agreement"]) == (2, 50.0)
    assert summary["disagreements"] == ["S002: Deniz Pop, Alp Electronic, unresolved"]
    pd.DataFrame({"song": ["S002"], "genre": ["Pop"]}).to_csv(tmp_path / "final.csv", index=False)
    batch.import_labels(tmp_path / "final.csv", "final")
    assert library.final_label(batch.test_records()["S002"]) == "Pop"
    assert batch.agreement()["disagreements"] == ["S002: Deniz Pop, Alp Electronic, final Pop"]


def test_fma_overlap_ignores_case_and_accents(tmp_path):
    from genre_detector import batch
    root = config.DATA / "raw" / "fma_metadata"
    root.mkdir(parents=True)
    columns = pd.MultiIndex.from_tuples([("set", "subset"), ("artist", "name")])
    pd.DataFrame([["small", "edgard varese"], ["large", "Pearl Jam"]], columns=columns, index=[1, 2]).to_csv(root / "tracks.csv")
    songs = tmp_path / "songs.csv"
    pd.DataFrame({"id": ["S068", "S072"], "artist": ["Edgard Varèse", "Pearl Jam"], "title": ["a", "b"]}).to_csv(songs, index=False)
    assert batch.fma_overlap(songs) == ["S068 Edgard Varèse"]
