from __future__ import annotations

import re
import shutil
import unicodedata
import uuid
from pathlib import Path

import librosa
import pandas as pd
import soundfile as sf
from sklearn.metrics import cohen_kappa_score

from . import audio, config, library
from .storage import now

AUDIO_TYPES = (".mp3", ".wav", ".flac")
DEFAULT_SOURCE = "YouTube official audio upload, converted to MP3"


def read_songs(songs_csv: Path | None = None) -> pd.DataFrame:
    return pd.read_csv(songs_csv or config.MANIFESTS / "test-songs.csv", dtype=str).fillna("").set_index("id")


def song_number(path: Path) -> str | None:
    match = re.match(r"s\d{3}", path.stem.strip(), re.IGNORECASE)
    return match.group(0).upper() if match else None


def test_records() -> dict:
    return {record["song_number"]: record for record in library.all_records() if record.get("split") == "test" and record.get("song_number")}


def import_songs(folder: Path, source: str = DEFAULT_SOURCE, songs_csv: Path | None = None) -> dict:
    from .api import analyze_record
    songs = read_songs(songs_csv)
    existing = test_records()
    checksums = {record["checksum"] for record in library.all_records()}
    added, skipped = [], []
    for path in sorted(item for item in Path(folder).iterdir() if item.suffix.lower() in AUDIO_TYPES):
        number = song_number(path)
        if number not in songs.index:
            skipped.append(f"{path.name}: the name must start with a song number from test-songs.csv")
            continue
        if number in existing:
            skipped.append(f"{path.name}: {number} is already imported")
            continue
        digest = audio.checksum(path)
        if digest in checksums:
            skipped.append(f"{path.name}: the same audio file is already in the library")
            continue
        song_id = str(uuid.uuid4())
        stored = config.UPLOADS / f"{song_id}{path.suffix.lower()}"
        shutil.copyfile(path, stored)
        row = songs.loc[number]
        record = {"id": song_id, "song_number": number, "filename": path.name, "stored_filename": stored.name, "title": f"{number} {row['title']}", "artist": row["artist"], "source": row.get("source") or source, "rights": "Private evaluation copy; not redistributed", "checksum": digest, "created_at": now(), "split": "test", "annotations": {}, "prediction_history": []}
        try:
            analyze_record(record)
        except ValueError as error:
            stored.unlink(missing_ok=True)
            skipped.append(f"{path.name}: {error}")
            continue
        existing[number] = record
        checksums.add(digest)
        added.append(number)
    return {"added": added, "skipped": skipped, "not_imported_yet": [number for number in songs.index if number not in existing]}


def export_excerpts(folder: Path) -> int:
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    records = test_records()
    for number, record in sorted(records.items()):
        # The same seconds the models analyze, kept in stereo for listening.
        signal, rate = librosa.load(config.UPLOADS / record["stored_filename"], sr=44100, mono=False, offset=record["excerpt_start"], duration=config.CLIP_SECONDS)
        sf.write(folder / f"{number}.mp3", signal.T, rate, format="MP3")
    pd.DataFrame({"song": sorted(records), "genre": "", "notes": ""}).to_csv(folder / "labels-template.csv", index=False)
    return len(records)


def genre_key(text: str) -> str:
    return re.sub(r"[^a-z]", "", text.casefold())


def read_sheet(path: Path) -> pd.DataFrame:
    # Excel saves plain CSV in the Windows code page and CSV UTF-8 with a byte-order mark.
    try:
        return pd.read_csv(path, dtype=str, encoding="utf-8-sig").fillna("")
    except UnicodeDecodeError:
        return pd.read_csv(path, dtype=str, encoding="cp1252").fillna("")


def import_labels(path: Path, who: str) -> int:
    sheet = read_sheet(path)
    if "notes" not in sheet:
        sheet["notes"] = ""
    sheet = sheet[sheet["genre"].str.strip() != ""]
    records = test_records()
    genres = {genre_key(genre): genre for genre in config.GENRES}
    problems = []
    for row in sheet.itertuples():
        record = records.get(row.song.strip().upper())
        if record is None:
            problems.append(f"{row.song}: not an imported final-test song")
        elif who == "final" and len(record.get("annotations", {})) < 2:
            problems.append(f"{row.song}: needs both independent labels before a final label")
        if genre_key(row.genre) not in genres:
            problems.append(f"{row.song}: '{row.genre}' is not one of the eight genres")
    if problems:
        raise ValueError("Nothing was imported:\n" + "\n".join(problems))
    for row in sheet.itertuples():
        record = records[row.song.strip().upper()]
        genre = genres[genre_key(row.genre)]
        if who == "final":
            library.update_record(record["id"], {"adjudicated_label": genre})
        else:
            library.annotate(record["id"], who, genre, row.notes.strip())
    return len(sheet)


def agreement() -> dict:
    records = test_records()
    labeled = [record for _, record in sorted(records.items()) if all(person in record.get("annotations", {}) for person in library.ANNOTATORS)]
    deniz = [record["annotations"]["deniz"]["genre"] for record in labeled]
    alp = [record["annotations"]["alp"]["genre"] for record in labeled]
    disagreements = []
    for record, first, second in zip(labeled, deniz, alp):
        if first != second:
            final = library.final_label(record)
            disagreements.append(f"{record['song_number']}: Deniz {first}, Alp {second}, " + (f"final {final}" if final else "unresolved"))
    return {
        "test_songs": len(records),
        "labeled_by_both": len(labeled),
        "percent_agreement": round(100 * sum(a == b for a, b in zip(deniz, alp)) / len(labeled), 1) if labeled else None,
        "cohen_kappa": round(float(cohen_kappa_score(deniz, alp)), 3) if labeled else None,
        "disagreements": disagreements,
    }


def plain(text: str) -> str:
    return unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode().casefold().strip()


def fma_overlap(songs_csv: Path | None = None) -> list[str]:
    tracks = pd.read_csv(config.DATA / "raw" / "fma_metadata" / "tracks.csv", index_col=0, header=[0, 1], low_memory=False)
    small = tracks[tracks[("set", "subset")] == "small"]
    fma = {plain(name) for name in small[("artist", "name")].dropna()}
    return [f"{number} {row['artist']}" for number, row in read_songs(songs_csv).iterrows() if plain(row["artist"]) in fma]
