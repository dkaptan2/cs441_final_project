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


if __name__ == "__main__":
    main()
