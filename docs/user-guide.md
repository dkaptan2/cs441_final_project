# Genre Studio: quick user guide

## 1. Install and start

Requirements: Python 3.11, Node.js 22.12+ (24 recommended), Git, a modern browser, and enough storage for FMA. A GPU is optional. The application uses a local Python environment and does not require paid APIs.

In PowerShell, from the repository folder:

```powershell
.\scripts\setup.ps1
.\Start-GenreStudio.ps1
```

Open http://127.0.0.1:8000. Keep the terminal running; Ctrl+C stops the app. If port 8000 is occupied, use `./Start-GenreStudio.ps1 -Port 8001`.

If PowerShell prevents running a script, use these equivalent commands directly:

```powershell
py -3.11 -m venv .venv
.venv/Scripts/python.exe -m pip install --use-feature=truststore --upgrade pip
.venv/Scripts/python.exe -m pip install -r requirements-lock.txt
.venv/Scripts/python.exe -m pip install -e '.[dev]' --no-deps
$env:NODE_USE_SYSTEM_CA = '1'
npm.cmd --prefix web ci
npm.cmd --prefix web run build
.venv/Scripts/python.exe -m genre_detector.cli serve
```

On macOS/Linux, create a Python 3.11 virtual environment and substitute `.venv/bin/python` for `.venv/Scripts/python.exe`, and `npm` for `npm.cmd`. The setup scripts are Windows-specific; the application is Python/JavaScript.

## 2. Use the studio

1. In **Studio**, drop a WAV, MP3, or FLAC file, or choose **Browse audio**. Use 30 seconds to 20 minutes of audio, under 100 MB.
2. Play the selected 30-second excerpt and switch between waveform and spectrogram. The default excerpt is centered in a longer song.
3. Review estimated tempo, spectral centroid (a rough indication of brightness), and RMS level (average signal energy, not LUFS).
4. Choose a trained model and click **Detect genre**. The ranked scores describe the model's preference among the eight supported genres; they are not calibrated certainty.
5. Use **Compare** to analyze the same excerpt with the newest saved model from each family.

The app starts with no trained model on a fresh clone. Playback and feature exploration still work. Train a model using the next section before expecting predictions. Invalid or silent recordings produce an error instead of a fabricated result. Test songs reserved for final evaluation cannot be used for ordinary predictions.

## 3. Download data and train

Download FMA-small audio and its metadata:

```powershell
.venv/Scripts/python.exe scripts/download_fma.py all
```

The audio archive is approximately 7.2 GiB, with a separate metadata archive. Allow roughly 20 GB for downloads, extracted data, and initial artifacts. The downloader resumes interrupted transfers and checks published archive hashes. Audio stays outside Git.

In **Experiments**, start with **KNN / 50 or 100 songs per genre**, then train **MLP / the same sample size**. After verifying the flow, choose the full dataset. Progress appears while the app remains usable. Features are cached, so later acoustic-feature runs are faster. All counts and scores shown are measured values.

FMA is split by artist into training and validation. Feature scaling is fitted only on training data. The MLP uses validation macro F1 for early stopping. Compare accuracy, macro F1, per-genre errors, and the confusion matrix. These are development results, not the final course evaluation. Download per-song validation predictions from the results panel.

Optional pretrained audio features require PyTorch, `panns-inference`, and the official PANNs Cnn14 checkpoint. For CPU use:

```powershell
.venv/Scripts/python.exe -m pip install torch --index-url https://download.pytorch.org/whl/cpu
.venv/Scripts/python.exe -m pip install panns-inference==0.1.1
.venv/Scripts/python.exe scripts/setup_embeddings.py
```

The setup script verifies the checkpoint in `artifacts/checkpoints/Cnn14.pth` and installs AudioSet's label vocabulary in the upstream wrapper's `~/panns_data/` cache. Restart the app after installing packages. The model choice stays disabled until its dependency and checkpoint are present. Acoustic KNN and MLP do not need PyTorch; pretrained feature extraction can be substantially slower on CPU.

## 4. Find songs for your own evaluation

The course requires the team to collect and label its own test songs. A held-out FMA split, GTZAN, or another pre-labeled ML benchmark does not satisfy this.

Candidate sources include your own recordings, recordings shared with permission by musicians you know, and permitted artist downloads from ordinary music catalogs or release pages. [Jamendo Music](https://www.jamendo.com/) and artist releases found through [Bandcamp Discover](https://bandcamp.com/discover) are possible starting points. Search a genre or related subgenre, listen to candidates, and use the artist's permitted download option. Check each track's download and reuse terms; a public streaming page does not automatically permit downloading or redistributing its audio. Do not circumvent streaming-service protections.

Aim for **32 pilot songs (4 per genre)** and **160 final-test songs (20 per genre)**. Prefer different artists; if needed, cap at two songs per artist. Include varied examples rather than choosing only obvious songs. Avoid artists and recordings already in the FMA development collection. Source tags help you find candidates, but the team must listen and assign its own labels.

Record title, artist, source URL or recording provenance, and license/permission notes in **Song library**. The app stores a file checksum and excerpt offset automatically. Do not commit raw songs to Git. Share manifests and permitted audio/access instructions with your teammate and graders.

## 5. Create labels

Supported labels: Electronic, Experimental, Folk, Hip-Hop, Instrumental, International, Pop, Rock. Before final collection, agree on a short genre guide using the FMA taxonomy and examples from the training data.

1. Upload the song, then open **Song library**. Save its provenance and choose **Pilot** or **Final test** before running predictions.
2. Select your name under **Annotating as**. Listen to the exact analysis excerpt and assign the closest supported genre; add notes about ambiguity.
3. Have your teammate independently repeat this under their own name. Their label is hidden in the labeling view until you save yours. This is a workflow aid, not authenticated user accounts.
4. Matching labels become the final label. If they disagree, discuss the excerpt together and save the agreed label. If no single label is defensible, keep the song outside the primary single-label test and record why.
5. Export the CSV manifest. Keep the original individual annotations and disagreements as evidence for the report.

Use one master collection for the team. The two annotator names are local roles, not online accounts; Git shares the program but does not synchronize your songs, labels, or trained models. Both people can label independently in the same app, or record their own labels separately and enter those human-assigned labels into the master collection. Keep the original annotation records. **Annotation history JSON** exports the complete audit trail; **Export CSV** gives the current labels. If moving the master collection to another computer, close the app and copy `data/uploads/` and `data/manifests/library.json` together, with the appropriate permission to share the audio. Do not overwrite a teammate's independently edited collection.

Important boundaries: Instrumental does not mean every song without singing; International does not mean every non-English song; Experimental is not a catch-all for unfamiliar music. Establish examples and exclusions during the pilot, before seeing test predictions. Changing an excerpt clears its annotations because it changes the audio being labeled.

## 6. Final evaluation

Finish model and feature decisions using FMA validation and pilot material. Then collect and double-label the final test set. Every test record needs an artist, source, and resolved label. Include all eight genres.

In **Experiments**, select at least two trained models and use **Freeze selected models & data**. This locks the test manifest and records model hashes. Run the final evaluation once the collection is ready. The evaluation checks for changed artifacts, retains failed predictions in the denominator, and compares the first two selected models using paired bootstrap samples grouped by artist. Select the baseline first and the proposed model second. Saved results live under `artifacts/runs/`.

The app rejects moving a song already used for prediction into the final test. It checks exact duplicate files and known training-artist names, but the team must also review alternate spellings, covers, remixes, and near-duplicates manually. Approximately 80% external-test accuracy is a target, not a promised outcome.

## 7. How it works and where things live

Audio -> mono 32 kHz / 30-second excerpt -> acoustic features or frozen audio embeddings -> training-fitted scaler -> KNN or MLP -> eight genre scores.

Acoustic features include MFCCs, chroma, spectral statistics, energy, zero crossings, and rhythm summaries. KNN compares feature vectors with training examples. The MLP learns a nonlinear mapping from those features to genre labels. The optional PANNs path uses a pretrained audio network for feature extraction and learns its own genre classifier.

- `src/genre_detector/`: shared Python audio, data, ML, evaluation, and API code.
- `web/`: React/TypeScript interface. `npm.cmd --prefix web run dev` starts frontend development while the Python API runs separately.
- `data/raw/`, `data/features/`, `data/uploads/`: local data and caches, excluded from Git.
- `data/manifests/`: saved splits and annotation records. Review sharing rights and personal information before committing records.
- `artifacts/models/`, `artifacts/jobs/`, `artifacts/runs/`: trained models, progress records, and evaluation results.
- `pyproject.toml`, `requirements-lock.txt`, and `web/package-lock.json`: dependency definitions and tested dependency versions.

Core libraries: librosa/soundfile for audio, NumPy/pandas for data, scikit-learn for classifiers, SciPy for numerical work, Matplotlib for spectrograms, FastAPI/Uvicorn for the local API, and React/Vite/Lucide for the interface. Optional: PyTorch/PANNs. No EQ, compression, or mixing-recommendation feature is included.

For common problems: choose a longer file if an excerpt is too short; verify the dataset download before training; use the tested Python version; rebuild the frontend after UI changes; and use the app's visible job error when a training run fails. Never label a software test or synthetic signal as real project evaluation data.
