from __future__ import annotations

import io
import threading
from pathlib import Path

import librosa
import numpy as np

from .config import ARTIFACTS, SAMPLE_RATE

_embedding_model = None
_embedding_lock = threading.Lock()


def handcrafted(signal: np.ndarray) -> tuple[np.ndarray, dict]:
    magnitude = np.abs(librosa.stft(signal, n_fft=2048, hop_length=512))
    power = magnitude ** 2
    mel = librosa.feature.melspectrogram(S=power, sr=SAMPLE_RATE, n_mels=64)
    mfcc = librosa.feature.mfcc(S=librosa.power_to_db(mel + 1e-10), n_mfcc=20)
    centroid = librosa.feature.spectral_centroid(S=magnitude, sr=SAMPLE_RATE)
    bandwidth = librosa.feature.spectral_bandwidth(S=magnitude, sr=SAMPLE_RATE)
    rolloff = librosa.feature.spectral_rolloff(S=magnitude, sr=SAMPLE_RATE)
    rms = librosa.feature.rms(S=magnitude)
    onset = librosa.onset.onset_strength(S=librosa.power_to_db(mel + 1e-10), sr=SAMPLE_RATE, hop_length=512)
    tempo = float(librosa.feature.tempo(onset_envelope=onset, sr=SAMPLE_RATE, hop_length=512)[0])
    feature_groups = [
        mfcc, librosa.feature.delta(mfcc),
        librosa.feature.chroma_stft(S=power, sr=SAMPLE_RATE),
        centroid, bandwidth, rolloff,
        librosa.feature.spectral_contrast(S=magnitude, sr=SAMPLE_RATE),
        librosa.feature.spectral_flatness(S=magnitude),
        librosa.feature.zero_crossing_rate(signal), rms,
        onset[np.newaxis, :],
    ]
    vector = np.concatenate([stat for group in feature_groups for stat in (np.mean(group, axis=1), np.std(group, axis=1))] + [np.array([tempo])]).astype(np.float32)
    vector = np.nan_to_num(vector, nan=0.0, posinf=0.0, neginf=0.0)
    summary = {
        "tempo_bpm": round(tempo, 1),
        "spectral_centroid_hz": round(float(centroid.mean())),
        "spectral_bandwidth_hz": round(float(bandwidth.mean())),
        "rms_dbfs": round(float(20 * np.log10(max(np.sqrt(np.mean(signal ** 2)), 1e-10))), 1),
        "feature_count": int(len(vector)),
        "mfcc_means": np.round(mfcc.mean(axis=1), 3).tolist(),
    }
    return vector, summary


def embedding_available() -> bool:
    import importlib.util
    return importlib.util.find_spec("panns_inference") is not None and (ARTIFACTS / "checkpoints" / "Cnn14.pth").exists() and (Path.home() / "panns_data/class_labels_indices.csv").exists()


def pretrained(signal: np.ndarray) -> np.ndarray:
    global _embedding_model
    if not embedding_available():
        raise ValueError("PANNs is not installed or its checkpoint is missing. See the user guide's optional embedding setup.")
    with _embedding_lock:
        if _embedding_model is None:
            import torch
            from panns_inference import AudioTagging
            torch.set_num_threads(4)
            _embedding_model = AudioTagging(checkpoint_path=str(ARTIFACTS / "checkpoints" / "Cnn14.pth"), device="cuda" if torch.cuda.is_available() else "cpu")
        segments = np.stack(np.split(signal, 3))
        _, vectors = _embedding_model.inference(segments)
        return vectors.mean(axis=0).astype(np.float32)


def spectrogram_png(signal: np.ndarray) -> bytes:
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    mel = librosa.feature.melspectrogram(y=signal, sr=SAMPLE_RATE, n_fft=2048, hop_length=512, n_mels=80)
    values = librosa.power_to_db(mel, ref=np.max)
    figure = Figure(figsize=(10, 2.6), dpi=120, facecolor="#161922")
    canvas = FigureCanvasAgg(figure)
    axis = figure.add_subplot(111)
    axis.imshow(values, origin="lower", aspect="auto", extent=(0, 30, 0, 80), cmap="magma", vmin=-80, vmax=0)
    axis.set_xlabel("Time (seconds)", color="#bdc3d2")
    axis.set_ylabel("Mel band", color="#bdc3d2")
    axis.tick_params(colors="#bdc3d2")
    for spine in axis.spines.values():
        spine.set_visible(False)
    figure.tight_layout()
    output = io.BytesIO()
    canvas.print_png(output)
    return output.getvalue()
