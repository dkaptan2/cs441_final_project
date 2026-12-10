from __future__ import annotations

import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="Genre Studio local application and ML pipeline")
    commands = parser.add_subparsers(dest="command", required=True)
    serve = commands.add_parser("serve", help="Start the local app")
    serve.add_argument("--port", type=int, default=8000)
    training = commands.add_parser("train", help="Train on FMA with an artist-grouped validation split")
    training.add_argument("--kind", choices=["knn", "manual_mlp", "embedding_mlp"], default="knn")
    training.add_argument("--limit-per-class", type=int, default=100)
    training.add_argument("--epochs", type=int, default=60)
    predict = commands.add_parser("predict", help="Predict a local audio file")
    predict.add_argument("file", type=Path)
    predict.add_argument("--model", required=True)
    commands.add_parser("models", help="List trained models")
    songs = commands.add_parser("import-songs", help="Add a folder of final-test audio named by song number")
    songs.add_argument("folder", type=Path)
    songs.add_argument("--source", default=None, help="Provenance note saved with every imported song")
    excerpts = commands.add_parser("export-excerpts", help="Write each final-test excerpt as S###.mp3 and a blank label sheet")
    excerpts.add_argument("folder", type=Path)
    labels = commands.add_parser("import-labels", help="Load one annotator's label sheet, or final labels for disagreements")
    labels.add_argument("file", type=Path)
    labels.add_argument("--who", choices=["deniz", "alp", "final"], required=True)
    commands.add_parser("agreement", help="Annotator agreement, Cohen's kappa and disagreements")
    commands.add_parser("check-fma", help="List final-test artists that also appear in FMA-small")
    args = parser.parse_args()
    from .config import ensure_directories
    ensure_directories()
    if args.command == "serve":
        import uvicorn
        uvicorn.run("genre_detector.api:app", host="127.0.0.1", port=args.port)
    elif args.command == "train":
        from .models import train
        result = train(args.kind, args.limit_per_class, epochs=args.epochs, progress=lambda message, fraction: print(f"{fraction:.1%} {message}", flush=True))
        print(json.dumps(result, indent=2))
    elif args.command == "models":
        from .models import list_models
        print(json.dumps(list_models(), indent=2))
    elif args.command == "predict":
        from .audio import load_excerpt
        from .models import predict_signal
        signal, _, _ = load_excerpt(args.file)
        print(json.dumps(predict_signal(signal, args.model), indent=2))
    elif args.command == "import-songs":
        from .batch import DEFAULT_SOURCE, import_songs
        result = import_songs(args.folder, args.source or DEFAULT_SOURCE)
        print(f"Added {len(result['added'])} songs.")
        for line in result["skipped"]:
            print("Skipped " + line)
        print(f"{len(result['not_imported_yet'])} listed songs are not imported yet.")
    elif args.command == "export-excerpts":
        from .batch import export_excerpts
        print(f"Wrote {export_excerpts(args.folder)} excerpts and labels-template.csv to {args.folder}")
    elif args.command == "import-labels":
        from .batch import import_labels
        try:
            print(f"Saved {import_labels(args.file, args.who)} labels for {args.who}.")
        except ValueError as error:
            raise SystemExit(str(error))
    elif args.command == "agreement":
        from .batch import agreement
        print(json.dumps(agreement(), indent=2))
    elif args.command == "check-fma":
        from .batch import fma_overlap
        overlap = fma_overlap()
        print("\n".join(overlap) if overlap else "No final-test artist appears in FMA-small.")


if __name__ == "__main__":
    main()
