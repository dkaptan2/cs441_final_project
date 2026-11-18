import { useCallback, useEffect, useRef, useState } from "react";
import {
  Activity,
  ArrowDownToLine,
  ArrowRight,
  AudioLines,
  BookOpen,
  Check,
  ChevronRight,
  CircleHelp,
  Disc3,
  FlaskConical,
  FolderOpen,
  Headphones,
  Layers3,
  LoaderCircle,
  LockKeyhole,
  Music2,
  Pause,
  Play,
  Plus,
  Radio,
  SlidersHorizontal,
  Sparkles,
  Upload,
  X,
} from "lucide-react";

type Genre = string;
type Prediction = {
  model_id: string;
  model_name: string;
  genre: Genre;
  scores: { genre: Genre; score: number }[];
  milliseconds: number;
};
type Metrics = {
  accuracy: number;
  macro_f1: number;
  count: number;
  confusion_matrix: number[][];
};
type Model = {
  id: string;
  name: string;
  kind: string;
  train_count: number;
  validation_count: number;
  feature_count: number;
  metrics: Metrics;
  created_at: string;
  history: { epoch: number; macro_f1: number }[];
};
type Track = {
  id: string;
  filename: string;
  title: string;
  artist: string;
  source: string;
  rights: string;
  split: "demo" | "pilot" | "test";
  duration: number;
  excerpt_start: number;
  waveform: number[];
  audio_url: string;
  spectrogram_url: string;
  features: {
    tempo_bpm: number;
    spectral_centroid_hz: number;
    spectral_bandwidth_hz: number;
    rms_dbfs: number;
    feature_count: number;
  };
  annotations: Record<string, { genre: string; notes: string }>;
  annotation_count?: number;
  final_label?: string;
  prediction_history: unknown[];
};
type Job = {
  id: string;
  title: string;
  status: string;
  progress: number;
  message: string;
};
type Evaluation = {
  id: string;
  created_at: string;
  metrics: Record<string, Metrics>;
  comparison: {
    first_model: string;
    second_model: string;
    accuracy_difference_95ci: number[];
    macro_f1_difference_95ci: number[];
  };
  failures: unknown[];
};
type Status = {
  genres: string[];
  models: Model[];
  dataset: {
    metadata_ready: boolean;
    audio_ready: boolean;
    audio_files: number;
  };
  embeddings_ready: boolean;
  freeze: { song_count: number } | null;
  jobs: Job[];
  track_count: number;
};
type Page = "studio" | "compare" | "library" | "experiments";

async function api<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch("/api" + path, options);
  if (!response.ok) {
    const error = await response
      .json()
      .catch(() => ({ detail: response.statusText }));
    throw new Error(
      typeof error.detail === "string"
        ? error.detail
        : "Check the input values and try again.",
    );
  }
  return response.json();
}
const post = (body?: unknown): RequestInit => ({
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: body === undefined ? undefined : JSON.stringify(body),
});
const time = (seconds: number) =>
  `${Math.floor(seconds / 60)}:${String(Math.floor(seconds % 60)).padStart(2, "0")}`;
const percentage = (value: number) => `${(value * 100).toFixed(1)}%`;
const shortName = (model: Model) =>
  model.kind === "knn"
    ? "Nearest neighbors"
    : model.kind === "manual_mlp"
      ? "Acoustic MLP"
      : "Pretrained audio MLP";

function ScoreBars({ prediction }: { prediction: Prediction }) {
  return (
    <div className="score-list">
      {prediction.scores.map((row, index) => (
        <div className="score-row" key={row.genre}>
          <div className="score-label">
            <span>{row.genre}</span>
            <span>{percentage(row.score)}</span>
          </div>
          <div className="score-track">
            <div
              className={index === 0 ? "score-fill primary" : "score-fill"}
              style={{ width: `${row.score * 100}%` }}
            />
          </div>
        </div>
      ))}
    </div>
  );
}

function Player({ track, spectrum }: { track: Track; spectrum: boolean }) {
  const player = useRef<HTMLAudioElement>(null);
  const [playing, setPlaying] = useState(false);
  const [position, setPosition] = useState(0);
  useEffect(() => {
    setPosition(0);
    setPlaying(false);
  }, [track.id, track.excerpt_start]);
  const toggle = () => {
    const audio = player.current;
    if (!audio) return;
    if (playing) audio.pause();
    else {
      if (
        audio.currentTime < track.excerpt_start ||
        audio.currentTime >= track.excerpt_start + 30
      )
        audio.currentTime = track.excerpt_start;
      void audio.play();
    }
  };
  return (
    <div className="audio-view">
      <audio
        key={track.id}
        ref={player}
        src={track.audio_url}
        preload="metadata"
        onPlay={() => setPlaying(true)}
        onPause={() => setPlaying(false)}
        onEnded={() => setPlaying(false)}
        onTimeUpdate={() => {
          const audio = player.current!;
          setPosition(Math.max(0, audio.currentTime - track.excerpt_start));
          if (audio.currentTime >= track.excerpt_start + 30) audio.pause();
        }}
      />
      {spectrum ? (
        <img
          className="spectrogram"
          src={track.spectrogram_url + "?offset=" + track.excerpt_start}
          alt="Mel spectrogram of the selected 30-second excerpt"
        />
      ) : (
        <div className="wave-area">
          <svg
            className="waveform"
            viewBox="0 0 900 140"
            preserveAspectRatio="none"
            role="img"
            aria-label="Audio amplitude across the selected 30-second excerpt"
          >
            {track.waveform.map((amplitude, index) => (
              <rect
                key={index}
                x={index * 5}
                y={70 - Math.max(2, amplitude * 62)}
                width="3"
                height={Math.max(4, amplitude * 124)}
                rx="1.5"
                fill={
                  index / track.waveform.length <= position / 30
                    ? "var(--accent)"
                    : "var(--wave)"
                }
              />
            ))}
          </svg>
          <div className="wave-ticks">
            <span>{time(track.excerpt_start)}</span>
            <span>{time(track.excerpt_start + 10)}</span>
            <span>{time(track.excerpt_start + 20)}</span>
            <span>{time(track.excerpt_start + 30)}</span>
          </div>
        </div>
      )}
      <div className="playback">
        <button
          className="play-button"
          onClick={toggle}
          aria-label={playing ? "Pause audio" : "Play audio"}
        >
          {playing ? (
            <Pause size={17} />
          ) : (
            <Play size={17} fill="currentColor" />
          )}
        </button>
        <span className="play-time">{time(position)}</span>
        <input
          className="seek"
          aria-label="Playback position in excerpt"
          type="range"
          min="0"
          max="30"
          step="0.1"
          value={Math.min(position, 30)}
          onChange={(event) => {
            const value = Number(event.target.value);
            setPosition(value);
            if (player.current)
              player.current.currentTime = track.excerpt_start + value;
          }}
        />
        <span className="muted">0:30</span>
        <span className="excerpt-label">ANALYSIS EXCERPT</span>
      </div>
    </div>
  );
}

export default function App() {
  const [page, setPage] = useState<Page>("studio");
  const [status, setStatus] = useState<Status | null>(null);
  const [tracks, setTracks] = useState<Track[]>([]);
  const [track, setTrack] = useState<Track | null>(null);
  const [modelId, setModelId] = useState("");
  const [predictions, setPredictions] = useState<Prediction[]>([]);
  const [spectrum, setSpectrum] = useState(false);
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [annotator, setAnnotator] = useState<"deniz" | "alp">("deniz");
  const [selectedSong, setSelectedSong] = useState("");
  const [details, setDetails] = useState({
    title: "",
    artist: "",
    source: "",
    rights: "",
    split: "pilot",
  });
  const [label, setLabel] = useState("");
  const [notes, setNotes] = useState("");
  const [kind, setKind] = useState("knn");
  const [sampleSize, setSampleSize] = useState(100);
  const [neighbors, setNeighbors] = useState(5);
  const [units, setUnits] = useState(128);
  const [selectedResult, setSelectedResult] = useState("");
  const [freezeModels, setFreezeModels] = useState<string[]>([]);
  const [guide, setGuide] = useState("");
  const [dragging, setDragging] = useState(false);
  const [evaluations, setEvaluations] = useState<Evaluation[]>([]);
  const input = useRef<HTMLInputElement>(null);
  const selected = tracks.find((row) => row.id === selectedSong);
  const activeJob = status?.jobs.find((job) =>
    ["queued", "running"].includes(job.status),
  );
  const resultModel =
    status?.models.find((model) => model.id === selectedResult) ||
    status?.models[0];
  const prediction = predictions.find((row) => row.model_id === modelId);
  const selectedModel = status?.models.find((model) => model.id === modelId);
  const latestModels = (status?.models || []).filter(
    (model, index, all) =>
      all.findIndex((other) => other.kind === model.kind) === index,
  );

  const refresh = useCallback(async () => {
    const [nextStatus, library, results] = await Promise.all([
      api<Status>("/status"),
      api<Track[]>("/library?annotator=" + annotator),
      api<Evaluation[]>("/evaluation/results"),
    ]);
    setStatus(nextStatus);
    setTracks(library);
    setEvaluations(results);
    setModelId((current) => current || nextStatus.models[0]?.id || "");
  }, [annotator]);
  useEffect(() => {
    void refresh().catch((reason) => setError(reason.message));
    const timer = setInterval(() => {
      void refresh().catch(() => {});
    }, 5000);
    return () => clearInterval(timer);
  }, [refresh]);
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [page]);
  useEffect(() => {
    if (!selected) return;
    setDetails({
      title: selected.title,
      artist: selected.artist,
      source: selected.source,
      rights: selected.rights,
      split: selected.split,
    });
    setLabel(selected.annotations[annotator]?.genre || "");
    setNotes(selected.annotations[annotator]?.notes || "");
  }, [selectedSong, annotator]); // Preserve unsaved form edits during background refresh.

  const action = async (message: string, operation: () => Promise<void>) => {
    setBusy(message);
    setError("");
    setNotice("");
    try {
      await operation();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : String(reason));
    } finally {
      setBusy("");
    }
  };
  const upload = (file?: File) => {
    if (!file || busy) return;
    void action("Reading audio and extracting features…", async () => {
      const form = new FormData();
      form.append("file", file);
      const uploaded = await api<Track>("/audio", {
        method: "POST",
        body: form,
      });
      setTrack(uploaded);
      setPredictions([]);
      await refresh();
      setSelectedSong(uploaded.id);
      if (page !== "library") setPage("studio");
    });
  };
  const runPrediction = (compare = false) =>
    void action(
      compare ? "Comparing trained models…" : "Finding the closest genre…",
      async () => {
        if (!track) return;
        const response = await api<{ predictions: Prediction[] }>(
          `/audio/${track.id}/predict`,
          post({
            model_ids: compare
              ? latestModels.map((model) => model.id)
              : [modelId],
          }),
        );
        setPredictions(response.predictions);
        await refresh();
        if (compare) setPage("compare");
      },
    );
  const openTrack = (value: Track) => {
    setTrack(value);
    setPredictions([]);
    setPage("studio");
  };
  const nav = [
    { id: "studio" as Page, label: "Studio", icon: AudioLines },
    { id: "compare" as Page, label: "Compare", icon: Layers3 },
    { id: "library" as Page, label: "Song library", icon: FolderOpen },
    { id: "experiments" as Page, label: "Experiments", icon: FlaskConical },
  ];

  return (
    <div className="app-shell">
      <aside className="sidebar" inert={!!guide}>
        <button
          className="brand"
          onClick={() => setPage("studio")}
          aria-label="Genre Studio home"
        >
          <span className="brand-symbol">
            <AudioLines size={25} />
          </span>
          <span>
            genre<span className="brand-light">studio</span>
            <small>A LITTLE CLOSER TO YOUR SOUND</small>
          </span>
        </button>
        <div className="nav-caption">WORKSPACE</div>
        <nav aria-label="Main navigation">
          {nav.map((item) => (
            <button
              key={item.id}
              aria-label={item.label}
              className={"nav-item " + (page === item.id ? "active" : "")}
              aria-current={page === item.id ? "page" : undefined}
              onClick={() => setPage(item.id)}
            >
              <item.icon size={19} />
              <span>{item.label}</span>
              {page === item.id && <span className="nav-dot" />}
            </button>
          ))}
        </nav>
        <div className="sidebar-note">
          <span className="small-dot" />
          <span>
            All audio stays local<small>Your files. Your workspace.</small>
          </span>
        </div>
        <div className="sidebar-bottom">
          <button
            className="nav-item"
            onClick={() =>
              void action("Opening guide…", async () => {
                const response = await api<{ text: string }>("/guide");
                setGuide(response.text);
              })
            }
          >
            <BookOpen size={18} />
            Quick guide
            <ChevronRight size={15} />
          </button>
          <div className="project-signature">
            <span className="project-avatar">441</span>
            <span>
              Music Genre Detector<small>CS 441 · Fall 2026</small>
            </span>
          </div>
        </div>
      </aside>
      <main className="main" inert={!!guide}>
        <header className="topbar">
          <div className="breadcrumb">
            WORKSPACE <ChevronRight size={12} />
            <span>{nav.find((item) => item.id === page)?.label}</span>
          </div>
          <div className="topbar-actions">
            <button
              className="icon-button"
              aria-label="Open user guide"
              onClick={() =>
                void action("Opening guide…", async () => {
                  const response = await api<{ text: string }>("/guide");
                  setGuide(response.text);
                })
              }
            >
              <BookOpen size={16} />
            </button>
            <div className="local-badge">
              <span />
              LOCAL SESSION
            </div>
          </div>
        </header>
        {error && (
          <div className="banner error" role="alert">
            <span>{error}</span>
            <button aria-label="Dismiss error" onClick={() => setError("")}>
              <X size={17} />
            </button>
          </div>
        )}
        {notice && (
          <div className="banner success" role="status">
            <Check size={17} />
            <span>{notice}</span>
            <button
              aria-label="Dismiss notification"
              onClick={() => setNotice("")}
            >
              <X size={17} />
            </button>
          </div>
        )}
        {busy && (
          <div className="busy-banner" role="status">
            <LoaderCircle className="spin" size={17} />
            {busy}
          </div>
        )}
        <input
          ref={input}
          type="file"
          accept=".wav,.mp3,.flac"
          className="visually-hidden"
          aria-label="Choose audio file"
          onChange={(event) => {
            upload(event.target.files?.[0]);
            event.target.value = "";
          }}
        />

        {page === "studio" && (
          <div className="page-content">
            <div className="page-heading">
              <div>
                <div className="eyebrow">THE LISTENING ROOM</div>
                <h1>
                  A new perspective
                  <br />
                  on your sound<span className="accent">.</span>
                </h1>
                <p>
                  Bring a track. Explore its texture. Find its closest genre.
                </p>
              </div>
              <span className="round-illustration" aria-hidden="true">
                <Disc3 size={56} strokeWidth={1} />
                <span className="orbit-dot" />
              </span>
            </div>
            <div className="studio-grid">
              <div className="studio-left">
                <section className="panel track-panel">
                  <div className="panel-heading">
                    <div>
                      <span className="step">01</span>
                      <h2>Your audio</h2>
                    </div>
                    <button
                      className="text-button"
                      disabled={!!busy}
                      onClick={() => input.current?.click()}
                    >
                      <Plus size={15} />
                      {track ? "Change track" : "Choose file"}
                    </button>
                  </div>
                  {track ? (
                    <>
                      <div className="track-identity">
                        <span className="track-art">
                          <Music2 size={26} />
                        </span>
                        <div>
                          <h3>{track.title}</h3>
                          <p>
                            {track.filename} <span>·</span>{" "}
                            {time(track.duration)} <span>·</span>{" "}
                            {track.split === "test"
                              ? "Final test · predictions protected"
                              : "Local audio"}
                          </p>
                        </div>
                        <span className="format-tag">
                          {track.filename.split(".").pop()?.toUpperCase()}
                        </span>
                      </div>
                      <div
                        className="view-tabs"
                        role="group"
                        aria-label="Audio visualization"
                      >
                        <button
                          className={!spectrum ? "selected" : ""}
                          onClick={() => setSpectrum(false)}
                        >
                          <Activity size={14} />
                          Waveform
                        </button>
                        <button
                          className={spectrum ? "selected" : ""}
                          onClick={() => setSpectrum(true)}
                        >
                          <Radio size={14} />
                          Spectrogram
                        </button>
                      </div>
                      <Player track={track} spectrum={spectrum} />
                      <details className="excerpt-settings">
                        <summary>
                          <SlidersHorizontal size={14} />
                          Excerpt settings
                          <span>
                            {time(track.excerpt_start)}–
                            {time(track.excerpt_start + 30)}
                          </span>
                        </summary>
                        <form
                          onSubmit={(event) => {
                            event.preventDefault();
                            const form = new FormData(event.currentTarget);
                            void action(
                              "Analyzing selected excerpt…",
                              async () => {
                                const updated = await api<Track>(
                                  `/audio/${track.id}/analyze`,
                                  post({ start: Number(form.get("start")) }),
                                );
                                setTrack(updated);
                                setPredictions([]);
                                await refresh();
                              },
                            );
                          }}
                        >
                          <label>
                            Start in seconds
                            <input
                              key={track.id}
                              name="start"
                              type="number"
                              min="0"
                              max={Math.max(0, track.duration - 30)}
                              step="0.1"
                              defaultValue={track.excerpt_start}
                            />
                          </label>
                          <button
                            className="button secondary"
                            disabled={
                              !!busy ||
                              (track.split === "test" && !!status?.freeze)
                            }
                          >
                            Update excerpt
                          </button>
                        </form>
                        <p>
                          Changing the excerpt clears any annotations for this
                          track.
                        </p>
                      </details>
                    </>
                  ) : (
                    <div
                      className={"dropzone " + (dragging ? "dragging" : "")}
                      onDragOver={(event) => {
                        event.preventDefault();
                        setDragging(true);
                      }}
                      onDragLeave={() => setDragging(false)}
                      onDrop={(event) => {
                        event.preventDefault();
                        setDragging(false);
                        upload(event.dataTransfer.files[0]);
                      }}
                    >
                      <div className="upload-orbit">
                        <Upload size={27} />
                      </div>
                      <h3>Drop a track into your studio</h3>
                      <p>
                        WAV, MP3 or FLAC · At least 30 seconds · Up to 100 MB
                      </p>
                      <button
                        className="button secondary"
                        disabled={!!busy}
                        onClick={() => input.current?.click()}
                      >
                        Browse audio
                        <ArrowRight size={16} />
                      </button>
                      <span className="drop-note">
                        <LockKeyhole size={12} />
                        Processed on this computer
                      </span>
                    </div>
                  )}
                </section>
                {track && (
                  <section
                    className="feature-strip"
                    aria-label="Audio features"
                  >
                    <div>
                      <span>ESTIMATED TEMPO</span>
                      <strong>
                        {track.features.tempo_bpm}
                        <small>BPM</small>
                      </strong>
                    </div>
                    <div>
                      <span>SPECTRAL CENTROID</span>
                      <strong>
                        {(track.features.spectral_centroid_hz / 1000).toFixed(
                          2,
                        )}
                        <small>kHz</small>
                      </strong>
                    </div>
                    <div>
                      <span>RMS LEVEL</span>
                      <strong>
                        {track.features.rms_dbfs}
                        <small>dBFS</small>
                      </strong>
                    </div>
                  </section>
                )}
                <section className="panel model-panel">
                  <div className="panel-heading">
                    <div>
                      <span className="step">02</span>
                      <h2>Choose your model</h2>
                    </div>
                    <span className="subtle-tag">
                      {status?.models.length || 0} AVAILABLE
                    </span>
                  </div>
                  {status?.models.length ? (
                    <>
                      <label className="model-picker">
                        <span className="model-icon">
                          <Sparkles size={20} />
                        </span>
                        <select
                          value={modelId}
                          onChange={(event) => {
                            setModelId(event.target.value);
                            setPredictions([]);
                          }}
                          aria-label="Prediction model"
                        >
                          {status.models.map((model) => (
                            <option key={model.id} value={model.id}>
                              {shortName(model)} ·{" "}
                              {model.train_count.toLocaleString()} training
                              songs
                            </option>
                          ))}
                        </select>
                      </label>
                      <div className="model-footer">
                        <span>
                          {selectedModel?.feature_count} audio features · Eight
                          genres
                        </span>
                        <button
                          className="button primary"
                          disabled={!!busy || !track || track.split === "test"}
                          onClick={() => runPrediction()}
                        >
                          <Sparkles size={16} />
                          Detect genre
                        </button>
                      </div>
                    </>
                  ) : (
                    <div className="model-empty">
                      <span>Train a model to start listening.</span>
                      <p>
                        Audio playback and feature exploration work before
                        training.
                      </p>
                      <button
                        className="button secondary"
                        onClick={() => setPage("experiments")}
                      >
                        Set up an experiment
                        <ArrowRight size={16} />
                      </button>
                    </div>
                  )}
                </section>
              </div>
              <section className="panel prediction-panel">
                <div className="panel-heading">
                  <div>
                    <span className="step">03</span>
                    <h2>The closest match</h2>
                  </div>
                  <Headphones size={18} className="muted" />
                </div>
                {prediction ? (
                  <>
                    <div className="prediction-hero" aria-live="polite">
                      <span className="eyebrow">PREDICTED GENRE</span>
                      <h2>{prediction.genre}</h2>
                      <span className="prediction-score">
                        {percentage(prediction.scores[0].score)}{" "}
                        <span>model score</span>
                      </span>
                    </div>
                    <ScoreBars prediction={prediction} />
                    <div className="prediction-note">
                      <CircleHelp size={14} />
                      <span>
                        Scores show relative model preference, not calibrated
                        certainty.
                      </span>
                    </div>
                    <button
                      className="button secondary full"
                      disabled={!!busy || latestModels.length < 2}
                      onClick={() => runPrediction(true)}
                    >
                      Compare models
                      <Layers3 size={16} />
                    </button>
                  </>
                ) : (
                  <div className="prediction-empty">
                    <div className="listening-symbol">
                      <AudioLines size={36} strokeWidth={1.3} />
                    </div>
                    <h3>Every track has a character.</h3>
                    <p>
                      Your genre ranking will appear here after you analyze a
                      song.
                    </p>
                    <div className="genre-cloud">
                      {(
                        status?.genres || [
                          "Electronic",
                          "Experimental",
                          "Folk",
                          "Hip-Hop",
                          "Instrumental",
                          "International",
                          "Pop",
                          "Rock",
                        ]
                      ).map((genre) => (
                        <span key={genre}>{genre}</span>
                      ))}
                    </div>
                  </div>
                )}
              </section>
            </div>
            {tracks.length > 0 && (
              <section className="recent-section">
                <div className="section-line">
                  <h2>Recently added</h2>
                  <button
                    className="text-button"
                    onClick={() => setPage("library")}
                  >
                    Open library
                    <ArrowRight size={14} />
                  </button>
                </div>
                <div className="recent-tracks">
                  {tracks
                    .slice(-3)
                    .reverse()
                    .map((item) => (
                      <button
                        className="recent-track"
                        key={item.id}
                        onClick={() => openTrack(item)}
                      >
                        <span className="mini-art">
                          <Music2 size={18} />
                        </span>
                        <span>
                          <strong>{item.title}</strong>
                          <small>
                            {time(item.duration)} ·{" "}
                            {item.split === "test"
                              ? "Final test"
                              : "Local track"}
                          </small>
                        </span>
                        <ChevronRight size={16} />
                      </button>
                    ))}
                </div>
              </section>
            )}
          </div>
        )}

        {page === "compare" && (
          <div className="page-content">
            <div className="page-heading">
              <div>
                <div className="eyebrow">DIFFERENT MODELS. ONE TRACK.</div>
                <h1>
                  Listen from every angle<span className="accent">.</span>
                </h1>
                <p>
                  Compare the latest model from each family on the same excerpt.
                </p>
              </div>
            </div>
            <div className="comparison-track panel">
              <Music2 size={22} />
              <div>
                <h3>{track?.title || "Choose a track in the studio"}</h3>
                <p>
                  {track
                    ? `${time(track.excerpt_start)}–${time(track.excerpt_start + 30)} · The same audio for every model`
                    : "Model scores are shown only after a real prediction."}
                </p>
              </div>
              <button
                className="button primary"
                disabled={
                  !track ||
                  !latestModels.length ||
                  !!busy ||
                  track.split === "test"
                }
                onClick={() => runPrediction(true)}
              >
                <Layers3 size={16} />
                Compare now
              </button>
            </div>
            {latestModels.length ? (
              <div className="comparison-grid">
                {latestModels.map((model) => {
                  const result = predictions.find(
                    (row) => row.model_id === model.id,
                  );
                  return (
                    <section className="panel comparison-card" key={model.id}>
                      <span className="eyebrow">
                        {model.kind === "knn"
                          ? "BASELINE"
                          : model.kind === "manual_mlp"
                            ? "CLASSIFIER COMPARISON"
                            : "LEARNED AUDIO FEATURES"}
                      </span>
                      <h2>{shortName(model)}</h2>
                      <p>{model.train_count.toLocaleString()} training songs</p>
                      {result ? (
                        <>
                          <h3 className="comparison-genre">{result.genre}</h3>
                          <ScoreBars prediction={result} />
                          <div className="comparison-timing">
                            {result.milliseconds.toLocaleString()} ms · Feature
                            extraction included when needed
                          </div>
                        </>
                      ) : (
                        <div className="waiting-result">
                          <AudioLines size={30} />
                          <span>Ready for this track</span>
                        </div>
                      )}
                    </section>
                  );
                })}
              </div>
            ) : (
              <div className="empty-state">
                <Layers3 size={36} />
                <h2>A comparison starts with trained models.</h2>
                <p>Train KNN and an MLP, then bring a song here.</p>
                <button
                  className="button secondary"
                  onClick={() => setPage("experiments")}
                >
                  Open experiments
                  <ArrowRight size={16} />
                </button>
              </div>
            )}
          </div>
        )}

        {page === "library" && (
          <div className="page-content">
            <div className="page-heading">
              <div>
                <div className="eyebrow">CURATE WITH CARE</div>
                <h1>
                  Your song collection<span className="accent">.</span>
                </h1>
                <p>
                  Keep sources, independent labels, and evaluation splits
                  together.
                </p>
              </div>
              <button
                className="button primary"
                disabled={!!busy}
                onClick={() => input.current?.click()}
              >
                <Plus size={16} />
                Add a song
              </button>
            </div>
            <div className="library-toolbar">
              <label>
                Annotating as
                <select
                  value={annotator}
                  onChange={(event) =>
                    setAnnotator(event.target.value as "deniz" | "alp")
                  }
                >
                  <option value="deniz">Deniz</option>
                  <option value="alp">Alp</option>
                </select>
              </label>
              <span className="muted">
                The other label stays hidden until you save your own.
              </span>
              <a className="button secondary" href="/api/library/export">
                <ArrowDownToLine size={15} />
                Export CSV
              </a>
              <a className="text-button" href="/api/library/export-json">
                Annotation history JSON
              </a>
            </div>
            <div className="library-grid">
              <section className="panel library-list">
                <div className="panel-heading">
                  <h2>
                    Tracks <span className="count">{tracks.length}</span>
                  </h2>
                  <span className="muted">Target: 160 final-test songs</span>
                </div>
                {tracks.length ? (
                  tracks.map((item) => (
                    <button
                      className={
                        "library-row " +
                        (selectedSong === item.id ? "selected" : "")
                      }
                      key={item.id}
                      onClick={() => setSelectedSong(item.id)}
                    >
                      <span className="mini-art">
                        <Music2 size={17} />
                      </span>
                      <span>
                        <strong>{item.title}</strong>
                        <small>
                          {item.artist || "Artist not recorded"} · {item.split}
                        </small>
                      </span>
                      <span className="label-state">
                        {item.final_label ||
                          `${item.annotation_count || 0}/2 labels`}
                      </span>
                    </button>
                  ))
                ) : (
                  <div className="empty-state compact">
                    <FolderOpen size={30} />
                    <p>Add the first song to begin your collection.</p>
                  </div>
                )}
              </section>
              <section className="panel annotation-panel">
                {selected ? (
                  <>
                    <div className="panel-heading">
                      <h2>Track details</h2>
                      <button
                        className="text-button"
                        onClick={() => openTrack(selected)}
                      >
                        Open audio
                        <ArrowRight size={14} />
                      </button>
                    </div>
                    <div className="annotation-excerpt">
                      <Player
                        key={selected.id}
                        track={selected}
                        spectrum={false}
                      />
                      <p className="small-copy">
                        Label this excerpt: {time(selected.excerpt_start)}–
                        {time(selected.excerpt_start + 30)}.
                      </p>
                    </div>
                    <form
                      className="details-form"
                      onSubmit={(event) => {
                        event.preventDefault();
                        void action("Saving track details…", async () => {
                          await api(`/library/${selected.id}`, {
                            ...post(details),
                            method: "PATCH",
                          });
                          await refresh();
                          setNotice("Track details saved.");
                        });
                      }}
                    >
                      <label>
                        Title
                        <input
                          value={details.title}
                          onChange={(event) =>
                            setDetails({
                              ...details,
                              title: event.target.value,
                            })
                          }
                        />
                      </label>
                      <label>
                        Artist
                        <input
                          value={details.artist}
                          onChange={(event) =>
                            setDetails({
                              ...details,
                              artist: event.target.value,
                            })
                          }
                          placeholder="A consistent artist name"
                        />
                      </label>
                      <label>
                        Source or recording provenance
                        <input
                          value={details.source}
                          onChange={(event) =>
                            setDetails({
                              ...details,
                              source: event.target.value,
                            })
                          }
                          placeholder="Source URL, or how you recorded it"
                        />
                      </label>
                      <label>
                        License / permission notes
                        <input
                          value={details.rights}
                          onChange={(event) =>
                            setDetails({
                              ...details,
                              rights: event.target.value,
                            })
                          }
                          placeholder="How this audio may be used or shared"
                        />
                      </label>
                      <label>
                        Collection
                        <select
                          value={details.split}
                          onChange={(event) =>
                            setDetails({
                              ...details,
                              split: event.target.value,
                            })
                          }
                        >
                          <option value="demo">
                            Demo · predictions allowed
                          </option>
                          <option value="pilot">
                            Pilot · development and labeling
                          </option>
                          <option value="test">
                            Final test · predictions protected
                          </option>
                        </select>
                      </label>
                      <button className="button secondary" disabled={!!busy}>
                        Save details
                        <Check size={15} />
                      </button>
                    </form>
                    <div className="annotation-divider" />
                    <h3>Your independent label</h3>
                    <p className="small-copy">
                      Listen to the analysis excerpt. Use the shared label guide
                      before checking another annotation.
                    </p>
                    <form
                      className="details-form"
                      onSubmit={(event) => {
                        event.preventDefault();
                        void action("Saving your annotation…", async () => {
                          await api(
                            `/library/${selected.id}/annotate`,
                            post({ annotator, genre: label, notes }),
                          );
                          await refresh();
                          setNotice("Independent annotation saved.");
                        });
                      }}
                    >
                      <label>
                        Genre
                        <select
                          required
                          value={label}
                          onChange={(event) => setLabel(event.target.value)}
                        >
                          <option value="">Choose a genre</option>
                          {status?.genres.map((genre) => (
                            <option key={genre}>{genre}</option>
                          ))}
                        </select>
                      </label>
                      <label>
                        Listening notes
                        <textarea
                          value={notes}
                          onChange={(event) => setNotes(event.target.value)}
                          placeholder="What made this the closest label? Note ambiguity."
                          rows={2}
                        />
                      </label>
                      <button
                        className="button primary"
                        disabled={!!busy || selected.split === "demo"}
                      >
                        Save as {annotator === "deniz" ? "Deniz" : "Alp"}
                        <Check size={15} />
                      </button>
                    </form>
                    {Object.keys(selected.annotations).length === 2 && (
                      <div className="annotation-review">
                        <h3>Compare annotations</h3>
                        <p>
                          Deniz: {selected.annotations.deniz.genre}
                          <br />
                          Alp: {selected.annotations.alp.genre}
                        </p>
                        {selected.final_label ? (
                          <span className="agreement">
                            <Check size={14} />
                            Final label: {selected.final_label}
                          </span>
                        ) : (
                          <label>
                            Resolve together
                            <select
                              defaultValue=""
                              onChange={(event) =>
                                void action(
                                  "Saving agreed label…",
                                  async () => {
                                    await api(`/library/${selected.id}`, {
                                      ...post({
                                        adjudicated_label: event.target.value,
                                      }),
                                      method: "PATCH",
                                    });
                                    await refresh();
                                  },
                                )
                              }
                            >
                              <option value="" disabled>
                                Choose the agreed label
                              </option>
                              {status?.genres.map((genre) => (
                                <option key={genre}>{genre}</option>
                              ))}
                            </select>
                          </label>
                        )}
                      </div>
                    )}
                  </>
                ) : (
                  <div className="empty-state compact">
                    <SlidersHorizontal size={30} />
                    <p>Select a track to record its source and labels.</p>
                  </div>
                )}
              </section>
            </div>
          </div>
        )}

        {page === "experiments" && (
          <div className="page-content">
            <div className="page-heading">
              <div>
                <div className="eyebrow">FROM AUDIO TO EVIDENCE</div>
                <h1>
                  Make every experiment count<span className="accent">.</span>
                </h1>
                <p>
                  Train on FMA. Validate on held-out artists. Save final testing
                  for the end.
                </p>
              </div>
            </div>
            <div className="experiment-grid">
              <section className="panel train-panel">
                <div className="panel-heading">
                  <h2>New training run</h2>
                  <FlaskConical size={18} className="muted" />
                </div>
                <form
                  className="details-form"
                  onSubmit={(event) => {
                    event.preventDefault();
                    void action("Starting training…", async () => {
                      await api(
                        "/train",
                        post({
                          kind,
                          limit_per_class: sampleSize,
                          neighbors,
                          hidden_units: units,
                          epochs: 60,
                          seed: 42,
                        }),
                      );
                      await refresh();
                      setNotice(
                        "Training is running in the background. You can continue using the studio.",
                      );
                    });
                  }}
                >
                  <label>
                    Model
                    <select
                      value={kind}
                      onChange={(event) => setKind(event.target.value)}
                    >
                      <option value="knn">KNN · acoustic features</option>
                      <option value="manual_mlp">
                        MLP · acoustic features
                      </option>
                      <option
                        value="embedding_mlp"
                        disabled={!status?.embeddings_ready}
                      >
                        MLP · pretrained audio{" "}
                        {!status?.embeddings_ready && "(setup needed)"}
                      </option>
                    </select>
                  </label>
                  <label>
                    FMA sample size
                    <select
                      value={sampleSize}
                      onChange={(event) =>
                        setSampleSize(Number(event.target.value))
                      }
                    >
                      <option value="50">Quick run · 50 per genre</option>
                      <option value="100">Starter · 100 per genre</option>
                      <option value="500">Larger · 500 per genre</option>
                      <option value="0">
                        Full FMA-small · up to 8,000 tracks
                      </option>
                    </select>
                  </label>
                  {kind === "knn" ? (
                    <label>
                      Neighbors
                      <select
                        value={neighbors}
                        onChange={(event) =>
                          setNeighbors(Number(event.target.value))
                        }
                      >
                        {[3, 5, 11, 21].map((value) => (
                          <option key={value}>{value}</option>
                        ))}
                      </select>
                    </label>
                  ) : (
                    <label>
                      Hidden units
                      <select
                        value={units}
                        onChange={(event) =>
                          setUnits(Number(event.target.value))
                        }
                      >
                        {[64, 128, 256].map((value) => (
                          <option key={value}>{value}</option>
                        ))}
                      </select>
                    </label>
                  )}
                  <div className="training-context">
                    <span>
                      <Check size={14} />
                      Artist-disjoint train/validation
                    </span>
                    <span>
                      <Check size={14} />
                      Training-only feature scaling
                    </span>
                    <span>
                      <Check size={14} />
                      Saved models and predictions
                    </span>
                  </div>
                  <button
                    className="button primary full"
                    disabled={
                      !!busy || !!activeJob || !status?.dataset.audio_ready
                    }
                  >
                    <Play size={15} />
                    Start training
                  </button>
                </form>
                <div className="dataset-status">
                  <span
                    className={
                      "small-dot " +
                      (status?.dataset.audio_ready ? "ready" : "")
                    }
                  />
                  <span>
                    {status?.dataset.audio_ready
                      ? `${status.dataset.audio_files.toLocaleString()} FMA audio files available`
                      : "FMA audio is downloading or not installed"}
                  </span>
                </div>
              </section>
              <section className="panel runs-panel">
                <div className="panel-heading">
                  <h2>Training activity</h2>
                  <span className="subtle-tag">LOCAL COMPUTE</span>
                </div>
                {status?.jobs.length ? (
                  status.jobs.slice(0, 4).map((job) => (
                    <div className="job" key={job.id}>
                      <div className="job-heading">
                        <strong>{job.title}</strong>
                        <span className={"job-status " + job.status}>
                          {job.status}
                        </span>
                      </div>
                      <div
                        className="job-progress"
                        role="progressbar"
                        aria-label={job.title}
                        aria-valuenow={Math.round(job.progress * 100)}
                        aria-valuemin={0}
                        aria-valuemax={100}
                      >
                        <span style={{ width: `${job.progress * 100}%` }} />
                      </div>
                      <p>{job.message}</p>
                    </div>
                  ))
                ) : (
                  <div className="empty-state compact">
                    <FlaskConical size={32} />
                    <h3>Ready for the first experiment.</h3>
                    <p>Progress and real results will appear here.</p>
                  </div>
                )}
              </section>
            </div>
            <section className="results-section">
              <div className="section-line">
                <h2>Validation results</h2>
                <span className="muted">
                  FMA development results · Not the final external test
                </span>
              </div>
              {status?.models.length ? (
                <>
                  <div className="model-results">
                    {status.models.map((model) => (
                      <button
                        key={model.id}
                        className={
                          "result-card " +
                          (resultModel?.id === model.id ? "selected" : "")
                        }
                        onClick={() => setSelectedResult(model.id)}
                      >
                        <span>{shortName(model)}</span>
                        <strong>
                          {percentage(model.metrics.accuracy)}
                          <small>accuracy</small>
                        </strong>
                        <div>
                          <span>
                            Macro F1 <b>{model.metrics.macro_f1.toFixed(3)}</b>
                          </span>
                          <span>{model.validation_count} validation songs</span>
                        </div>
                      </button>
                    ))}
                  </div>
                  {resultModel && (
                    <section className="panel matrix-panel">
                      <div className="panel-heading">
                        <h2>{shortName(resultModel)} · Confusion matrix</h2>
                        <a
                          className="text-button"
                          href={`/api/models/${resultModel.id}/predictions`}
                        >
                          <ArrowDownToLine size={15} />
                          Predictions JSON
                        </a>
                        <a
                          className="text-button"
                          href={`/api/models/${resultModel.id}/figure`}
                        >
                          <ArrowDownToLine size={15} />
                          Figure PNG
                        </a>
                      </div>
                      <div className="matrix-container">
                        <table className="matrix">
                          <caption>
                            Rows: true genre · Columns: predicted genre
                          </caption>
                          <thead>
                            <tr>
                              <th scope="col">True / predicted</th>
                              {status.genres.map((genre) => (
                                <th scope="col" key={genre}>
                                  {genre}
                                </th>
                              ))}
                            </tr>
                          </thead>
                          <tbody>
                            {resultModel.metrics.confusion_matrix.map(
                              (row, index) => (
                                <tr key={index}>
                                  <th scope="row">{status.genres[index]}</th>
                                  {row.map((count, column) => (
                                    <td
                                      key={column}
                                      style={{
                                        background: `rgba(167, 153, 245, ${count === 0 ? 0.025 : 0.12 + (count / Math.max(1, ...row)) * 0.43})`,
                                      }}
                                    >
                                      {count}
                                    </td>
                                  ))}
                                </tr>
                              ),
                            )}
                          </tbody>
                        </table>
                      </div>
                    </section>
                  )}
                </>
              ) : (
                <div className="blank-results">
                  No measured results yet. Complete a training run to see
                  accuracy, macro F1, and a confusion matrix.
                </div>
              )}
            </section>
            <section className="panel final-evaluation">
              <div>
                <div className="eyebrow">THE INDEPENDENT CHECK</div>
                <h2>Final external evaluation</h2>
                <p>
                  {status?.freeze
                    ? `${status.freeze.song_count} songs are frozen with the selected model artifacts.`
                    : "Collect and independently label your own songs before freezing models and running the final comparison."}
                </p>
              </div>
              <div className="freeze-controls">
                {!status?.freeze &&
                  status?.models.map((model) => (
                    <label className="checkbox-label" key={model.id}>
                      <input
                        type="checkbox"
                        checked={freezeModels.includes(model.id)}
                        onChange={(event) =>
                          setFreezeModels((current) =>
                            event.target.checked
                              ? [...current, model.id]
                              : current.filter((id) => id !== model.id),
                          )
                        }
                      />
                      {shortName(model)} · {model.train_count} training songs
                    </label>
                  ))}
                <button
                  className="button secondary"
                  disabled={
                    !!busy ||
                    !!activeJob ||
                    (!status?.freeze && freezeModels.length < 2)
                  }
                  onClick={() =>
                    void action(
                      status?.freeze
                        ? "Starting final evaluation…"
                        : "Checking and freezing evaluation…",
                      async () => {
                        if (status?.freeze) {
                          await api("/evaluation/run", post());
                          setNotice(
                            "The final evaluation is running. Results will be saved locally.",
                          );
                        } else {
                          await api(
                            "/evaluation/freeze",
                            post({ model_ids: freezeModels }),
                          );
                          setNotice(
                            "Models and test data are frozen. You can now run the final evaluation.",
                          );
                        }
                        await refresh();
                      },
                    )
                  }
                >
                  <LockKeyhole size={15} />
                  {status?.freeze
                    ? "Run final evaluation"
                    : "Freeze selected models & data"}
                </button>
                {!status?.freeze && (
                  <p className="small-copy">
                    Select the baseline first and the proposed model second for
                    the paired comparison.
                  </p>
                )}
              </div>
            </section>
            {evaluations.map((result) => (
              <section className="panel final-evaluation" key={result.id}>
                <div>
                  <div className="eyebrow">
                    EXTERNAL TEST · MEASURED RESULTS
                  </div>
                  <h2>{new Date(result.created_at).toLocaleDateString()}</h2>
                  <p>
                    {Object.entries(result.metrics).map(([id, metric]) => (
                      <span className="external-metric" key={id}>
                        {status?.models.find((model) => model.id === id)
                          ?.name || id}
                        : {percentage(metric.accuracy)} accuracy ·{" "}
                        {metric.macro_f1.toFixed(3)} macro F1 · {metric.count}{" "}
                        songs
                        <br />
                      </span>
                    ))}
                  </p>
                </div>
                <div>
                  <p>
                    Paired accuracy difference, second model minus first:
                    <br />
                    95% interval [
                    {result.comparison.accuracy_difference_95ci
                      .map((value) => `${(value * 100).toFixed(1)} pp`)
                      .join(", ")}
                    ]
                  </p>
                  <p>{result.failures.length} recorded prediction failures</p>
                  <a
                    className="button secondary"
                    href={`/api/evaluation/export/${result.id}`}
                  >
                    <ArrowDownToLine size={15} />
                    Export full results
                  </a>
                </div>
              </section>
            ))}
          </div>
        )}
        <footer className="footer">
          <span>Built for careful listening.</span>
          <span>
            8 genres <span>·</span> Local processing <span>·</span> CS 441
          </span>
        </footer>
      </main>
      {guide && (
        <div
          className="modal-backdrop"
          onClick={() => setGuide("")}
          onKeyDown={(event) => {
            if (event.key === "Escape") setGuide("");
          }}
        >
          <section
            role="dialog"
            aria-modal="true"
            aria-labelledby="guide-title"
            className="guide-modal"
            onClick={(event) => event.stopPropagation()}
          >
            <div className="panel-heading">
              <h2 id="guide-title">Genre Studio · Quick guide</h2>
              <button
                autoFocus
                className="icon-button"
                onClick={() => setGuide("")}
                aria-label="Close guide"
              >
                <X size={20} />
              </button>
            </div>
            <pre>{guide}</pre>
          </section>
        </div>
      )}
    </div>
  );
}
