"""Reproduce the ASR experiments from recorded outputs or fresh inference."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

from asrbench.audio import verify
from asrbench.files import REF, ROOT, read, write
from asrbench.masks import NAMES, regenerate
from asrbench.metrics import MODELS, blind_pairs, en_scores, meaning, paired_scores, ru_scores


def calculate():
    ru = read(REF / "ru.jsonl.gz")
    return {
        "ru": {model: ru_scores(ru, model) for model in MODELS},
        "en": en_scores(read(REF / "en.jsonl.gz")),
        "pair": paired_scores(read(REF / "paired.jsonl.gz")),
        "meaning": meaning(ru),
    }


def check(args):
    verify(args.decode)
    result = calculate()
    write(args.output, result)
    expected = json.loads((REF / "expected.json").read_bytes())
    for key, value in expected.items():
        actual = result
        for part in key.split("/"):
            actual = actual[part]
        if actual != value:
            raise ValueError(f"{key}: {actual!r}, expected {value!r}")
    print(f"{len(expected)} reference values match. Full results: {args.output}")
    for model, table in result["ru"].items():
        scores = table["groups"]["golos_crowd"]
        print(
            f"{model:>8}  Golos Crowd WER: {scores['base']['wer']:.2%} -> {scores['cut']['wer']:.2%}"
        )
    print("Paired control:", dict(result["pair"]["all"]))


def full(args):
    directory = args.output.resolve()
    if directory.exists() and any(directory.iterdir()):
        raise ValueError("Choose an empty directory for the full experiment")
    directory.mkdir(parents=True, exist_ok=True)
    cli = [sys.executable, str(ROOT / "benchmark.py")]
    masks = directory / "masks.json"
    cache = ["--cache", str(args.cache.resolve())]
    subprocess.run([*cli, "vad", *cache, "--output", masks], check=True)
    # Finish each process before loading another ASR model.
    for suite, model in [("ru", m) for m in MODELS] + [("en", "whisper"), ("pair", "whisper")]:
        cmd = [
            *cli,
            "run",
            "--suite",
            suite,
            "--model",
            model,
            *cache,
            "--output",
            directory / f"{suite}-{model}",
        ]
        if suite == "ru":
            cmd += ["--masks", masks]
        if model == "whisper":
            cmd += ["--backend", args.backend]
            if args.weights:
                cmd += ["--weights", args.weights]
        subprocess.run(cmd, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    verify_p = sub.add_parser(
        "check", help="Verify audio, recalculate all original metrics, check exact counts"
    )
    verify_p.add_argument(
        "--decode", action="store_true", help="Also decode and validate all input windows"
    )
    verify_p.add_argument("--output", type=Path, default=ROOT / "work/metrics.json")
    pairs = sub.add_parser("pairs", help="Export blind text pairs for independent semantic review")
    pairs.add_argument("--output", type=Path, default=ROOT / "work/pairs.jsonl")
    masks = sub.add_parser("vad", help="Rebuild masks for the complete Russian run")
    masks.add_argument("--names", nargs="+", choices=NAMES, default=NAMES)
    masks.add_argument("--output", type=Path, default=ROOT / "work/masks.json")
    run = sub.add_parser("run", help="Run a model and score its new responses")
    run.add_argument("--model", choices=MODELS, default="whisper")
    run.add_argument("--suite", choices=["ru", "en", "pair"], default="ru")
    run.add_argument("--backend", choices=["cpu", "metal", "cuda"], default="cpu")
    run.add_argument("--weights", type=Path, help="Original Whisper Q4_0 model, checked by SHA-256")
    run.add_argument(
        "--masks", type=Path, help="Optional replacement VAD intervals from the vad command"
    )
    run.add_argument("--demo", action="store_true", help="Use only the named examples")
    run.add_argument(
        "--output", type=Path, required=True, help="Empty folder for this model and suite"
    )
    all_runs = sub.add_parser(
        "full", help="Recompute all masks and run the six series sequentially"
    )
    all_runs.add_argument(
        "--backend", choices=["cpu", "metal", "cuda"], default="cpu", help="Whisper backend"
    )
    all_runs.add_argument(
        "--weights", type=Path, help="Use the same verified Q4_0 file in all Whisper runs"
    )
    all_runs.add_argument("--output", type=Path, required=True)
    for cmd in (masks, run, all_runs):
        cmd.add_argument(
            "--cache", type=Path, default=ROOT / "work/cache", help="Model and build cache"
        )
    score = sub.add_parser("score", help="Recompute metrics from the directory of a new run")
    score.add_argument("directory", type=Path)
    args = parser.parse_args()
    if args.action == "check":
        check(args)
    elif args.action == "pairs":
        samples = list(blind_pairs(read(REF / "ru.jsonl.gz")))
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x", encoding="utf-8") as f:
            for sample in samples:
                print(json.dumps(sample, ensure_ascii=False), file=f)
        print(f"{len(samples)} blind pairs: {args.output}")
    elif args.action == "full":
        full(args)
    elif args.action == "vad":
        args.cache = args.cache.resolve()
        regenerate(args)
    else:
        from asrbench import experiment

        if args.action == "score":
            experiment.rescore(args.directory)
        else:
            args.cache = args.cache.resolve()
            if args.weights:
                args.weights = args.weights.resolve()
            if args.model in ("tone", "vosk") and args.backend != "cpu":
                parser.error("T-one and Vosk use the CPU backend")
            experiment.run(args)


if __name__ == "__main__":
    main()
