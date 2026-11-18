from __future__ import annotations

import hashlib
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf

from .config import CLIP_SECONDS, SAMPLE_RATE

class AudioError(ValueError):
    pass


def checksum(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def audio_info(path: Path) -> dict:
    try:
        info = sf.info(path)
    except Exception as error:
        raise AudioError("This file could not be decoded. Use a valid WAV, MP3, or FLAC file.") from error
    if info.duration < CLIP_SECONDS - 0.25:
        raise AudioError("Please use at least 30 seconds of audio.")
    if info.duration > 20 * 60:
        raise AudioError("Please use a track no longer than 20 minutes.")
    return {"duration": round(info.duration, 3), "sample_rate": info.samplerate, "channels": info.channels}


def load_excerpt(path: Path, start: float | None = None) -> tuple[np.ndarray, float, dict]:
    info = audio_info(path)
    maximum = max(0.0, info["duration"] - CLIP_SECONDS)
    offset = maximum / 2 if start is None else float(start)
    if not np.isfinite(offset) or offset < 0 or offset > maximum + 0.25:
        raise AudioError("The selected 30-second excerpt is outside this track.")
    try:
        signal, _ = librosa.load(path, sr=SAMPLE_RATE, mono=True, offset=offset, duration=CLIP_SECONDS)
    except Exception as error:
        raise AudioError("The selected audio excerpt could not be decoded.") from error
    target = SAMPLE_RATE * CLIP_SECONDS
    if len(signal) < target - int(SAMPLE_RATE * 0.25):
        raise AudioError("The decoded excerpt is shorter than 30 seconds.")
    signal = np.pad(signal[:target], (0, max(0, target - len(signal))))
    if not np.all(np.isfinite(signal)):
        raise AudioError("This audio contains invalid sample values.")
    if float(np.sqrt(np.mean(signal.astype(np.float64) ** 2))) < 1e-6:
        raise AudioError("This excerpt is silent. Choose a different track or excerpt.")
    return signal, round(offset, 3), info


def waveform(signal: np.ndarray, bins: int = 180) -> list[float]:
    blocks = np.array_split(signal, bins)
    values = np.array([np.sqrt(np.mean(block.astype(np.float64) ** 2)) for block in blocks])
    scale = max(float(values.max()), 1e-9)
    return np.round(values / scale, 4).tolist()
