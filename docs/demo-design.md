# Local demo: Genre Studio

Working title: **Genre Studio**. This is the proposed interface for the genre detector, not a separate project. The goal is a polished local music workspace that supports the class demonstration and the team's experiments.

## Visual direction

Use a compact studio layout with a left navigation rail, clear typography, ample space around the waveform, and one restrained accent color. Support light and dark appearance; the dark version should feel comfortable beside audio-production software. Keep surfaces quiet, use readable contrast, and make genre rankings easy to compare.

The main screen should focus on the track: its name, playable audio, the selected analysis excerpt, a waveform, the predicted genre, and a ranked list of alternatives. Use small, purposeful transitions and real loading states. Keep configuration details in expandable sections.

Any design preview uses clearly marked illustrative data. The implemented app displays real model results and never fills unavailable metrics with plausible-looking numbers.

## Screens and interactions

| Screen | Main interactions | Data source |
| --- | --- | --- |
| Detect | Drop or select a file; play/pause/scrub; inspect the selected excerpt; run prediction; see all eight ranked scores | Uploaded audio and the selected saved model |
| Compare | Run the same excerpt through KNN and the MLP variants; compare predicted labels, rankings, disagreement, and latency | Actual predictions from each installed model |
| Explore audio | Switch waveform/spectrogram; inspect MFCC, spectral, rhythm, and energy summaries | Features extracted from the current excerpt |
| Data | Inspect class/split counts; play candidate songs; record independent labels and adjudication; inspect provenance and exclusions | Local manifests and annotation records |
| Experiments | Choose a bounded preset; start a real training run; view job progress, validation metrics, model settings, and saved runs | Local background jobs and experiment artifacts |
| Results | Compare validation results; show external-test results after model freeze; export tables, predictions, and scientific figures | Stored evaluation outputs |

The navigation can combine Explore audio into Detect and Results into Experiments to keep the first version to four main destinations: **Detect, Compare, Data, Experiments**.

### Detect: the demonstration centerpiece

1. Choose a demonstration track or upload WAV, MP3, or FLAC.
2. Show the file name, duration, audio player, and a visible 30-second analysis region. The default region follows the same deterministic rule used in evaluation.
3. Select an available model and click **Detect genre**.
4. Display the top genre and eight ranked scores. Make alternatives prominent when predictions are close. Scores are not labeled as calibrated certainty.
5. Open **Compare models** or **Explore audio** without re-uploading the track.

Allow excerpt changes for exploratory demo files and disclose the selected time range. Keep the frozen evaluation excerpt immutable. Changing an excerpt must invalidate the displayed prediction until re-analysis completes.

An audio player is for auditioning the input. The app does not modify the recording or present mixing recommendations.

### Data and annotation

Give collection work a usable home: a table with genre, source, annotation status, and playback, plus a focused labeling view. Hide the other teammate's label until an independent annotation is saved. Distinguish pilot/development data from final-test data. Show labeling progress and unresolved disagreements using real counts.

Final-test records can be curated and annotated before evaluation, but predictions remain hidden until the models and evaluation manifest are frozen. Changes after freeze create a new recorded version; they do not silently alter the reported result.

### Experiments and results

Offer named presets rather than a large grid of arbitrary controls. The initial controls select feature family, classifier, and a small validated parameter set. Training runs in a worker process with progress, completion/failure status, and a saved configuration. Do not block audio playback or the entire API while training.

Separate validation results from the final external test. Show accuracy, macro F1, per-class results, confusion matrices, and uncertainty where available. The **Run final evaluation** action is available only for frozen artifacts and the locked manifest. It is a deliberate workflow step, not a button used repeatedly to optimize test accuracy.

Export CSV/JSON and clean PNG/PDF experiment figures for the report. The team authors its own presentation materials in accordance with the assignment.

## Architecture

Use **React + Vite + TypeScript**, Tailwind for styling, accessible controls such as Radix/shadcn components, Lucide icons, WaveSurfer for playback/waveform interaction, and Recharts for interactive result views. Keep the chart library count small. Use Matplotlib on the Python side for standalone scientific figures.

Use **FastAPI** around the shared Python pipeline. During development, Vite proxies API calls. For the finished local demo, FastAPI serves the compiled frontend and API from a single process at an address such as `http://127.0.0.1:8000`. Bind to loopback by default. A documented launcher starts the app; no cloud hosting or account is needed for normal use after dependencies and model files are installed.

Proposed API responsibilities:

- Import audio and return a generated local ID, file metadata, and waveform samples.
- Serve the audio for local playback and expose the chosen excerpt.
- List available model versions and preprocessing settings.
- Predict for an audio ID and excerpt; return label order, scores, timing, and model version.
- Read/update annotation records with a change history.
- Start a configured extraction/training/evaluation job; return a job ID and allow status polling.
- Read experiment metrics and export results.

Keep large waveforms downsampled for display and reuse cached feature vectors. Limit upload size and duration, generate safe server-side paths, reject unsupported files, and avoid arbitrary file-path inputs. Store configuration and runs locally; a small SQLite database can track jobs/annotations while CSV/JSON manifests remain exportable.

Inference loads a saved model bundle containing the feature configuration, scaler, class order, classifier, and version. The UI never implements a second feature pipeline. If a model or checkpoint is unavailable, show a clear unavailable state rather than a fabricated prediction.

## Build order and finish criteria

1. Build the styled shell and Detect screen using explicit preview data while the baseline is being developed.
2. Connect real uploads, audio playback, and KNN predictions. Verify a known local song gives the same result through the CLI and UI.
3. Add Compare and the pretrained/MLP models when artifacts exist. Add waveform/spectrogram inspection.
4. Add manifest-backed annotation and results views, then bounded background training controls.
5. Check keyboard operation, desktop and narrow layouts, cancellation/error states, and a full end-to-end demonstration from a fresh app launch.

Aim for a complete Detect/Compare experience before expanding the management screens. Reserve approximately three to four focused person-days for the initial working UI and integration, with extra controls only after the data/model milestones are on schedule. Avoid accounts, deployment services, streaming recognition, a full audio editor, or a general experiment platform.

The local demo is complete when the team can launch it reproducibly, audition a real track, obtain real genre predictions, compare the trained models, inspect the supporting features, and view the experiment evidence without relying on a live training run during the presentation.
