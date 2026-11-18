from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

from .config import DATA, GENRES, MANIFESTS


def prepare_fma(limit_per_class: int = 0, seed: int = 42) -> pd.DataFrame:
    metadata = DATA / "raw" / "fma_metadata" / "tracks.csv"
    audio_root = DATA / "raw" / "fma_small"
    if not metadata.exists() or not (DATA / "raw" / "fma_small.zip.extracted").exists():
        raise ValueError("FMA is not downloaded yet. Run: python scripts/download_fma.py all")
    tracks = pd.read_csv(metadata, index_col=0, header=[0, 1], low_memory=False)
    mask = tracks[("set", "subset")].eq("small") & tracks[("track", "genre_top")].isin(GENRES)
    selected = tracks.loc[mask]
    rows = []
    for index, row in selected.iterrows():
        artist = row[("artist", "id")]
        if pd.isna(artist) or int(artist) <= 0:
            continue
        track_id = f"{index:06d}"
        path = audio_root / track_id[:3] / f"{track_id}.mp3"
        if path.exists():
            rows.append({"song_id": track_id, "path": str(path), "genre": row[("track", "genre_top")], "artist_id": str(int(artist)), "artist": str(row[("artist", "name")]), "title": str(row[("track", "title")])})
    frame = pd.DataFrame(rows)
    if frame.empty:
        raise ValueError("No usable FMA recordings were found.")
    if limit_per_class:
        frame = pd.concat([group.sample(min(limit_per_class, len(group)), random_state=seed) for _, group in frame.groupby("genre")], ignore_index=True)
    if frame.groupby("genre")["artist_id"].nunique().min() < 5:
        raise ValueError("Choose more tracks: each genre needs at least five artists for the grouped split.")
    splitter = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=seed)
    train, validation = next(splitter.split(frame, frame.genre, frame.artist_id))
    frame["split"] = "train"
    frame.loc[frame.index[validation], "split"] = "validation"
    if set(frame.iloc[train].artist_id) & set(frame.iloc[validation].artist_id):
        raise AssertionError("Artist overlap across splits")
    for split in ("train", "validation"):
        if set(frame.loc[frame.split == split, "genre"]) != set(GENRES):
            raise ValueError("This sample is too small for an artist-grouped eight-class split. Increase tracks per class.")
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    frame.to_csv(MANIFESTS / f"fma-{limit_per_class or 'all'}-seed{seed}.csv", index=False)
    return frame


def data_status() -> dict:
    metadata = DATA / "raw" / "fma_metadata" / "tracks.csv"
    root = DATA / "raw" / "fma_small"
    return {"metadata_ready": metadata.exists(), "audio_ready": (DATA / "raw" / "fma_small.zip.extracted").exists(), "audio_files": len(list(root.glob("*/*.mp3"))) if root.exists() else 0}
