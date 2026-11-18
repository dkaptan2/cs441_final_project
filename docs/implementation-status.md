# Implementation status

The local application implements the first genre-detection phase. It has no mixing recommendations or audio modification features.

## Implemented

- Local React/Vite interface served by FastAPI; bundled fonts and no cloud inference.
- WAV/MP3/FLAC upload, playback, a consistent 30-second excerpt, waveform, mel spectrogram, and acoustic summaries.
- 133 acoustic features; artist-grouped FMA train/validation splits; exact-file duplicate exclusion; training-only scaling.
- KNN and MLP classifiers, local feature caching, background jobs, persisted models, validation predictions, metrics, and confusion matrices.
- Optional verified PANNs Cnn14 setup, frozen 2,048-dimensional embeddings, and an MLP on those embeddings.
- Independent Deniz/Alp annotation views, provenance fields, disagreement resolution, and CSV export.
- Protection against using final-test songs for development predictions; frozen manifest/model hashes; paired artist-bootstrap comparison and exported final results.
- Setup/launch scripts, a user guide, a pilot labeling guide, and automated pipeline tests.

## Deliberate v1 choices

The planning document describes proposed experiments. The implementation uses scikit-learn's small CPU-friendly MLP with Adam and validation-based early stopping, rather than the initial PyTorch/AdamW/dropout proposal. It supports hidden-layer size and KNN-neighbor comparisons. A custom waveform player and CSS replace the initially proposed WaveSurfer/Tailwind stack. Annotation state is stored in atomic JSON files, without accounts or a SQLite service.

Saved run metadata describes the exact dataset size, settings, exclusions, and validation performance. Starter runs do not establish full-dataset or external-test performance. The full FMA dataset can be selected in the app for subsequent experiments.

## Work that requires the team

Finalize the genre guide through the pilot; collect and independently label the final songs; review artist identities and near-duplicates; perform the selected full experiments; freeze and evaluate the independent test set; write the final analysis and report; author the course-required slides and video.

The app checks exact file hashes and normalized artist names. It does not automatically recognize every re-encoding, alternate artist spelling, cover, remix, or overlap with PANNs' pretraining corpus. Those require data review. Classifier scores are uncalibrated, and unsupported genres can still be forced into one of the eight labels.
