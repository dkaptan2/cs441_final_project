# Music Genre Detector

CS 441 final project, Fall 2026. Team: Deniz Kaptan (`dkaptan2`) and Alp Ozdaryal (`ozdaryal`).

Genre Studio is a local music workspace for **Electronic, Experimental, Folk, Hip-Hop, Instrumental, International, Pop, and Rock**. It includes audio upload/playback, waveform and spectrogram inspection, KNN/MLP training, model comparison, independent annotation, and a protected final-evaluation workflow.

The React interface and Python API run together at `http://127.0.0.1:8000`. Training data, uploaded recordings, and trained models stay on your computer. A fresh clone requires setup and training; the interface never substitutes illustrative scores for real predictions.

![Genre Studio with a real model prediction](docs/assets/studio.png)

## Start on Windows

For everyday use, open PowerShell in this repository folder and run:

```powershell
.\Start-GenreStudio.ps1
```

Open [Genre Studio](http://127.0.0.1:8000). Keep PowerShell open while using the app. Press Ctrl+C there to stop it. After restarting Windows, run the same command again. Your saved songs and models are available across restarts.

On the project computer, try **Studio → Recently added → Food** (AWOL), select **MLP · pretrained audio**, click **Detect genre**, then **Compare models**. To try your own song, choose **Browse audio**.

For a fresh clone, install Python 3.11, Node.js 22.12+ (24 recommended), and Git. Run `.\scripts\setup.ps1` once before using the launcher. To download the FMA training data:

```powershell
.venv/Scripts/python.exe scripts/download_fma.py all
```

Use **Experiments** to train KNN and MLP with the same sample size. **Song library** supports collection notes and independent labels from both teammates. Final evaluation requires a separately collected and labeled test set; FMA validation results do not satisfy that course requirement. The `import-songs`, `export-excerpts`, `import-labels` and `agreement` commands handle the whole test set at once; see the user guide.

## Documentation

- [User guide](docs/user-guide.md): setup, using the app, dependencies, song sources, labeling, and evaluation.
- [160 song candidates](docs/test-song-candidates.md) for the team's own collection, with recording links and a [shuffled listening list](docs/test-song-listening-order.md).
- [Labeling guide](docs/labeling-guide.md): definitions and ambiguity rules to refine during the pilot.
- [Implementation status](docs/implementation-status.md): what v1 implements and what remains for the team.
- [Starter experiment results](reports/starter-results.md): measured comparison on the same 400-song development sample.

- [Implementation plan](docs/implementation-plan.md): scope, datasets, models, evaluation, milestones, and report requirements.
- [Local demo design](docs/demo-design.md): interface, interactions, architecture, and delivery order.

## Development checks

```powershell
.venv/Scripts/python.exe -m pytest
npm.cmd --prefix web run build
```

For frontend development, run the Python API and `npm.cmd --prefix web run dev` in separate terminals. Model code lives in `src/genre_detector/`; the interface lives in `web/`. Generated data and model artifacts are excluded from Git. Share those separately only where their licenses and access terms permit.

The proposal's mixing recommendations, EQ, compression, and loudness adjustments are deferred. The genre classifier's performance target is approximately 80% accuracy on an independently collected and team-labeled test set; this is a target, not a measured result.
