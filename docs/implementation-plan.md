# Music Genre Detector: implementation plan

Planning date: November 18, 2026. Course deadline in the supplied specification: Sunday, December 13, 2026, 11:59 p.m.

## 1. Scope and source of decisions

**User decisions:** plan the genre detector first; defer the mixing-recommendation reach goal; use all eight FMA-small genres; work in `dkaptan2/cs441_final_project`; include an attractive locally hosted demo.

**Course requirements:** the constraints below are drawn from the supplied assignment, report template, and proposal feedback. They are project requirements to account for, not instructions to perform submissions or other actions now.

**Recommendations:** the model choices, sample counts, split proportions, UI stack, and schedule below are proposed implementation decisions. They can be revised during development, before final test results are inspected.

Build a single-label, eight-class classifier. Input is an audio file; output is the predicted genre plus ranked model scores. The intended users remain independent artists and mixing engineers, who can use the result to organize tracks or identify possible genre reference material. Genre prediction does not establish whether a mix is good or provide mixing advice.

The eight labels are **Electronic, Experimental, Folk, Hip-Hop, Instrumental, International, Pop, and Rock**. A user's target genre is not a model input. File names, artist names, source websites, and existing genre tags are not model features.

The initial application handles tracks belonging to these labels. It does not claim to recognize every genre or reliably identify out-of-scope music. Show scores as relative model scores, not a calibrated probability that a subjective label is correct.

Excluded from this phase: EQ/compression/loudness recommendations, audio modification, listening tests of mixing quality, live microphone recognition, and training a large audio encoder from scratch.

## 2. Requirements that affect implementation

| Source | Requirement or feedback | Planned response |
| --- | --- | --- |
| Assignment and TA feedback | Final evaluation must use data the team collects and labels, not a benchmark test split | Create a separate external song collection; FMA is development data only |
| TA feedback | Separate genre classification from the reach goal | Train classifiers; evaluate accuracy and F1, not RMSE/MAE |
| TA feedback | Name the genres and performance target | Eight labels above; approximately 80% test accuracy is the aspiration |
| TA feedback | Consider features from an already-trained audio model | Compare handcrafted features with frozen PANNs audio embeddings |
| Assignment | Vary design choices and quantitatively compare models, including statistical evidence | Validation sweeps, a feature comparison, paired test predictions, and confidence intervals |
| Report template | Explain data collection, annotation, train/validation/test design, and contributions | Keep manifests, annotation records, split files, experiment logs, and a contribution log |
| Assignment and template | Report, accessible code/data links, and application video | Prepare these throughout development; verify grader access to the private repository |
| Assignment | Video/slides must not be AI-generated; video must not exceed six minutes | Reserve student time to author slides and record a video of at most six minutes total |

The specification also contains a temporary notice about whether submission will use Gradescope or a Google Form, alongside Gradescope instructions. Check the current course announcement before submission. The specification says no late days are available. Do not assume this plan resolves the submission notice or any ambiguity about video timing.

## 3. Data and annotation

### Training and validation

Use [FMA-small](https://github.com/mdeff/fma): 8,000 approximately 30-second recordings, balanced across eight genres, with metadata. The documented audio archive is approximately 7.2 GiB; allow additional disk space for extraction, metadata, model weights, and feature caches.

1. Download the audio and metadata, verify archive integrity, and join recordings to their top-level genre labels.
2. Audit decoding, duration, missing labels, missing artist IDs, and duplicates. Record excluded files and reasons.
3. Save a reproducible, approximately 80/20 training/validation split grouped by artist, with genre balance as close as feasible. Counts around 6,400/1,600 are estimates; grouping and exclusions determine actual counts. Quarantine unresolved identities or overlaps instead of silently splitting them.
4. Keep all clips, versions, and augmentations of a recording in the same split. Check exact duplicates and investigate likely duplicates using metadata and, when needed, audio fingerprints.
5. Use the same saved split for every model. Fit scalers or any learned feature transformation on training data only.

This replaces the published split for our development workflow. No portion of FMA becomes the course's final test set.

### Team-collected data

Recommended budget: **32 pilot songs plus 160 final test songs**. These counts are planning choices, not course minima.

| Collection | Target | Purpose |
| --- | --- | --- |
| Pilot/development | 4 songs per genre, 32 total | Refine the labeling guide and verify real-file ingestion; disclose any use for development |
| Final test | 20 songs per genre, 160 total | Compare frozen models on new recordings collected and labeled by the team |

Use independently sourced recordings, such as permitted artist downloads, appropriately licensed tracks from non-ML music catalogs, and the team's or consenting musicians' recordings. Jamendo or direct artist releases are candidate sources to check during the pilot. Do not reuse a prepared genre benchmark, its labels, or FMA recordings for this collection.

Prefer one song per artist; cap at two and aim for at least ten artists per genre if needed for feasibility. Keep pilot artists separate from final test artists and exclude known FMA artist/recording overlaps. Document source diversity, release dates, rights/access conditions, and any uncertainty about overlap with the pretrained encoder's original corpus.

Both teammates independently listen to the exact evaluation excerpt and assign a label before seeing predictions or each other's annotation. Source tags can help find candidates but do not replace team annotation. Record both original labels, agreement, confidence, adjudicated label, and a short rationale. Resolve disagreements together. Report initial agreement, optionally Cohen's kappa, and the number of unresolved or excluded tracks.

Create the label guide from FMA's taxonomy and training examples before final collection. Pay special attention to these ambiguities:

- Instrumental is a dataset category; absence of vocals alone does not make every song Instrumental.
- International is a broad FMA category, not a synonym for non-English vocals or an artist's nationality.
- Experimental is not a catch-all for unfamiliar or difficult music.

Set eligibility and ambiguity rules during the pilot. Keep a candidate log so exclusions are transparent. If unresolved mixed-genre songs are excluded from the primary single-label evaluation, describe that narrower population and retain them separately for qualitative analysis. Do not remove songs because the model predicts them incorrectly or fill quotas only with easy examples.

Each manifest row should include `song_id`, artist ID/name, title, source URL or recording provenance, acquisition date, access/license notes, audio checksum, excerpt start and duration, annotator labels, final label, and split. Freeze the final manifest and labels before final scoring. Team members may inspect audio and annotate it; model predictions and final metrics stay unavailable during model selection.

## 4. Shared audio processing

Use one processing implementation for training, evaluation, and the local demo:

1. Decode WAV, MP3, or FLAC; report unsupported/corrupt files clearly.
2. Convert to mono floating-point audio and resample to 32 kHz, matching the proposed PANNs checkpoint.
3. Use the supplied FMA clip. For longer external recordings, use a deterministic centered 30-second excerpt and save the offset. Establish a small decoding-duration tolerance in the pilot; reject genuinely short or silent inputs in the first version rather than inventing a prediction.
4. Extract features from that same excerpt for every model. Do not normalize loudness away in the initial feature experiment.
5. Cache features using the audio checksum, preprocessing settings, and extractor/checkpoint version. Produce one feature row and one prediction per song.

For manual features, start with MFCC means and standard deviations, delta-MFCC statistics, chroma, spectral centroid/bandwidth/rolloff/contrast, zero-crossing rate, RMS energy, and tempo/rhythm summaries. These give the baseline timbral, harmonic, dynamic, and rhythmic information. Log non-finite values and handle them using training-fitted preprocessing.

For pretrained features, use frozen [PANNs Cnn14](https://github.com/qiuqiangkong/panns_inference) embeddings. Split the 30 seconds into three 10-second windows and average their embeddings into one song representation. Train our own eight-class head; PANNs' native sound-event labels are not the genre output.

Run a 32-clip compatibility and timing pilot before processing the full dataset. Cache embeddings once. Use GPU acceleration if available, but make the basic classifiers CPU-capable. On Windows, download the official checkpoint explicitly rather than relying on the wrapper's shell `wget` call, and pin a tested environment. Record the checkpoint source and checksum.

## 5. Models and controlled experiments

| Model | Representation and training | Purpose |
| --- | --- | --- |
| Dummy classifier | Training-class priors / most-frequent label | Sanity reference; balanced eight-class chance is 12.5% |
| KNN baseline | Training-standardized handcrafted features | Directly implements the proposal's simple classification baseline |
| MLP with handcrafted features | Same feature vectors; small neural classifier | Tests whether the classifier helps and provides a practical fallback |
| Proposed MLP with pretrained features | Frozen PANNs embeddings; small neural classifier | Tests whether learned audio representations improve generalization |

Train the MLP with eight output classes, cross-entropy loss, AdamW, and validation-based early stopping. Keep the hidden architecture and tuning budget comparable across the two feature representations; their input dimensions will naturally differ.

Suggested bounded search:

- KNN: `k` in 3, 5, 11, 21; uniform or distance weighting; Euclidean distance after standardization.
- MLP: one hidden layer of 64 or 128 units; dropout 0.2 or 0.5; learning rate 0.001 or 0.0003; fixed initial weight decay 0.0001; batch size 64; at most 100 epochs with patience 10.
- Select settings by validation macro F1; use accuracy as a secondary measure and runtime/simplicity to break near-ties. Repeat selected MLP settings with three fixed seeds to assess training variability. Predeclare one seed for the final artifact; do not choose it using final test results.

An optional cheap diagnostic is logistic regression on the same embeddings. Add it only after the planned comparison runs end to end. Avoid broad architecture searches or encoder fine-tuning in this phase.

If pretrained extraction cannot be made reliable or completed within the available compute budget, finish KNN versus handcrafted-feature MLP and document the constraint. Frozen embeddings remain part of the recommended genre-detection plan, separate from the deferred mixing reach goal.

## 6. Evaluation and acceptance

**Target:** approximately 80% accuracy on the independently collected test set. This is an ambitious project objective, not a guaranteed result or a stated grading threshold. Use macro F1 for model selection and report it alongside accuracy so weak genres remain visible.

Before accessing final predictions, freeze the label vocabulary, preprocessing, split manifests, trained model artifacts, selected hyperparameters, and comparison procedure. Run all preselected models on the same final songs in one evaluation campaign. Choose the deployed model using development results; do not use the final test to start a new tuning cycle.

Required outputs:

- Overall accuracy and macro F1, plus per-class precision, recall, F1, and support.
- Confusion matrices and a table comparing models on validation and separately on the external test.
- Per-song predictions, scores, true labels, model version, and inference time.
- Confidence intervals and a paired comparison of the KNN baseline and the proposed model. Bootstrap the same sampled units for both models; resample by artist if artists repeat. Use, for example, 10,000 resamples and report 95% intervals for the metric difference. Do not claim a reliable improvement when the interval includes zero.
- A few correctly and incorrectly classified examples, including genre overlap and possible differences between FMA and the new collection.

The 160-song test will still have substantial uncertainty, especially at 20 songs per class. More runs on the same songs do not create more independent test examples. Report missed targets and ambiguous outcomes honestly; do not re-label or replace difficult test songs after seeing results.

Useful engineering checks: no overlap between splits; identical training/inference feature settings; stable feature dimensions and label order; scalers fitted only on training rows; prediction parity before/after saving a model; sensible failure for corrupt, short, or silent input; and evaluation denominators that include all eligible test songs, with failures reported explicitly.

## 7. Local demo and implementation structure

Build the music-studio interface specified in [the demo design](demo-design.md). Use React/Vite/TypeScript for the UI and FastAPI for local Python inference. Serve the built UI and API from one process bound to `127.0.0.1`; use a development proxy while building. All processing and stored audio remain local during demo use. Initial dataset/package/checkpoint acquisition needs internet access.

The demo should reuse the model pipeline, saved artifacts, and experiment outputs. Start with upload, playback, prediction, and comparison. Then add feature inspection, dataset/annotation views, and experiment controls. Run training as background jobs so the UI remains responsive. Final-test predictions require an explicit frozen evaluation state; routine demo controls operate on training, validation, pilot, or fresh demonstration audio.

Proposed structure, to be created during implementation:

```text
configs/                       # genres, preprocessing, splits, model settings
data/manifests/                 # sources, annotations, saved splits
data/raw/                      # local audio, excluded from Git
data/features/                 # cached vectors, excluded from Git
src/genre_detector/
  audio.py                     # decoding and consistent excerpt handling
  features.py                  # manual and pretrained feature extractors
  data.py                      # manifest validation and grouped splitting
  train.py                     # KNN/MLP training and run metadata
  evaluate.py                  # metrics, confidence intervals, prediction export
  predict.py                   # shared inference entry point
  api.py                       # local app endpoints and background job status
web/                           # React interface
artifacts/                     # versioned local model bundles and run results
reports/figures/                # exportable experiment figures
tests/                         # split, serialization, and inference checks
docs/                          # plan, labeling guide, data notes, contributions
```

Core dependencies: a tested Python 3.11 environment, NumPy/pandas, librosa/soundfile, scikit-learn, SciPy, PyTorch/PANNs, Matplotlib, FastAPI/Uvicorn, and a local audio decoder if needed. Frontend dependencies are listed in the demo design. Pin working versions after the pilot.

Keep raw audio, feature caches, credentials, and large checkpoints out of Git. Publish or share only data whose terms permit it; otherwise provide the manifest, authorized access instructions, and an appropriate description. Verify code and data access for graders before the deadline without changing repository visibility automatically.

## 8. Milestones and suggested ownership

| Dates in 2026 | Deliverable | Completion evidence |
| --- | --- | --- |
| Nov 18-20 | Label guide, 32-song pilot, data-source feasibility, extractor timing, UI design | Eight classes can be annotated; a real file reaches both feature paths |
| Nov 21-25 | FMA preparation, split audit, features, KNN; initial local Detect page | Reproducible baseline metrics and live upload-to-prediction flow |
| Nov 21-28, alongside modeling | Collect and double-label 160 test songs | Complete provenance/annotation manifest; final set locked before scoring |
| Nov 26-Dec 2 | MLP comparisons and bounded tuning; Compare and feature views | Saved models, validation results, working local model comparison |
| Dec 3-5 | Freeze models; external evaluation; finish data/experiment views | Final metrics, confidence intervals, confusion matrices, stable demo |
| Dec 6-9 | Error analysis, reproducibility check, report writing | Every report section supported by real evidence and accessible resources |
| Dec 10-12 | Student-authored slides and recorded video; submission checks | Publicly viewable video at most six minutes; report/code/data links verified |
| Dec 13 | Submission buffer | Submit using the confirmed course workflow before 11:59 p.m. |

Suggested division: Deniz leads the genre guide, source curation, and demo experience; Alp leads data processing, model training, and evaluation. Both independently annotate the collection, review the split design and results, and write their contributions. Treat this as a proposal for the team to adjust, not an assertion about work already done.

Prioritize: honest data collection and evaluation, then a complete Detect/Compare experience, then additional UI controls. If the schedule slips, reduce optional UI polish and extra experiments while preserving the required evaluation and report. Leave several days for the report and student-created presentation.

## 9. Report evidence to gather as work proceeds

| Template section | Evidence to preserve |
| --- | --- |
| Problem description | Main use case, exact inputs/outputs, eight labels, limits of genre inference |
| ML approach | Features, model diagrams/descriptions, training choices, search ranges, rationale |
| Data | Sources, sample counts, collection and annotation process, disagreements, splits, exclusions |
| Experiments and analysis | Validation and external-test tables, confusion matrices, uncertainty, failures |
| Application | Local demo workflow, screenshots, observed behavior and limitations |
| Application video | Link to the team's own publicly viewable recording |
| Acknowledgments/attribution | Code/data links, FMA and PANNs citations, other resources, contribution log |

The template gives substantial weight to approach, data, and experiments. The independent collection and controlled feature comparison provide useful substance to discuss; do not describe standard transfer learning as a novel algorithm. The assignment explicitly says reports without a valid code link will not be graded.

## 10. Sources consulted

- Supplied assignment: `CS 441 - Final Project Specification - FA26.pdf`, all three pages.
- Supplied template: `CS 441 - Final Project Report Template  - FA26.pdf`, all seven pages.
- Supplied Music Genre Detector proposal and Yihang Sun's feedback, submitted November 9, 2026.
- [FMA dataset documentation](https://github.com/mdeff/fma), checked November 18, 2026.
- [PANNs inference documentation](https://github.com/qiuqiangkong/panns_inference) and its inference implementation, checked November 18, 2026.

This document is a plan. Dataset counts beyond FMA's documented size, measured performance, runtime, and annotation outcomes must be replaced with actual observations during implementation.
