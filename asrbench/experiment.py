"""Run fresh inference with the archived masks or newly computed intervals."""

import json

from .audio import chunks, corpus, english, english_pcm, windows
from .engines import load
from .files import REF, digest, read, write
from .metrics import en_scores, index, paired_scores, ru_scores

DEMO = {
    "golos_crowd:1/252",
    "golos_crowd:0/6511",
    "golos_farfield:0/664",
    "nonspeech:noise_235594",
    "silence:digital_zero_5s",
}


def russian(args, decode):
    records = index(read(REF / "ru.jsonl.gz"))
    if args.masks:
        replacement = index(json.loads(args.masks.read_bytes()))
        if records.keys() != replacement.keys():
            raise ValueError("Mask IDs do not cover all recordings")
        for key, row in records.items():
            if row["samples"] != replacement[key]["samples"]:
                raise ValueError(key)
            row["masks"].update(replacement[key]["masks"])
    rate = 8000 if args.model == "tone" else 16000
    clips = {k: r for k, r in corpus().items() if not args.demo or k in DEMO}
    if args.demo and set(clips) != DEMO:
        raise ValueError("Missing example")
    selected = []
    for uid in clips:
        for i in range(windows(clips[uid])):
            item = records[uid, i]
            for spans in item["masks"].values():
                end = 0
                for a, b in spans:
                    if not end <= a < b <= item["samples"]:
                        raise ValueError(f"Invalid interval for {uid}")
                    end = b
            selected.append(
                dict(
                    id=uid,
                    window=i,
                    samples=item["samples"],
                    masks=item["masks"],
                    base={},
                    parts={args.model: []},
                )
            )

    def inputs(cut):
        for uid, clip in clips.items():
            for i, pcm in enumerate(chunks(clip, rate)):
                meta = records[uid, i]
                if abs(len(pcm) // 2 - meta["samples"] * rate / 16000) > 2:
                    raise ValueError(f"Unexpected PCM size for {uid}")
                if not cut:
                    yield pcm
                    continue
                for a, b in meta["masks"]["webrtc1"]:
                    if rate == 8000:
                        a, b = a // 2, (b + 1) // 2
                    yield pcm[2 * a : 2 * b]

    for item, text in zip(selected, decode("ru", inputs(False)), strict=True):
        item["base"][args.model] = text
    replies = iter(decode("ru", inputs(True)))
    for item in selected:
        for _ in item["masks"]["webrtc1"]:
            item["parts"][args.model].append(next(replies))
        yield item
    if next(replies, None) is not None:
        raise ValueError("Extra responses to WebRTC cuts")


def run(args):
    if args.suite != "ru" and args.model != "whisper":
        raise ValueError("Only Whisper was evaluated with English decoding")
    if args.weights and args.model != "whisper":
        raise ValueError("--weights is a Whisper Q4_0 file")
    if args.masks and args.suite != "ru":
        raise ValueError("--masks applies to the Russian experiment")
    if args.model == "gigaam" and args.backend == "metal":
        raise ValueError("Use cpu or cuda for GigaAM")
    dest = args.output
    dest.mkdir(parents=True, exist_ok=True)
    if any(dest.iterdir()):
        raise ValueError(f"Choose an empty output directory: {dest}")
    decode, weight_hash = load(args)
    config = dict(
        suite=args.suite,
        model=args.model,
        demo=args.demo,
        backend=args.backend,
        whisper_sha256=weight_hash,
        masks=digest(args.masks) if args.masks else "archived" if args.suite == "ru" else None,
    )
    write(dest / "config.json", config)
    if args.suite == "ru":
        iterator = russian(args, decode)
    else:
        entries = [
            r for r in english() if args.suite == "en" or r["group"] in ("silence", "nonspeech")
        ]
        if args.demo:
            first_read = next((r["id"] for r in entries if r["group"] == "read"), None)
            entries = [r for r in entries if r["id"] in DEMO or r["id"] == first_read]
        columns = {}
        for lang in ("ru", "en") if args.suite == "pair" else ("en",):
            columns[lang if args.suite == "pair" else "text"] = list(
                decode(lang, english_pcm(entries))
            )
        if any(len(v) != len(entries) for v in columns.values()):
            raise ValueError("Missing English or paired responses")
        iterator = (
            dict(id=r["id"], window=r["window"], **{k: v[i] for k, v in columns.items()})
            for i, r in enumerate(entries)
        )
    path = dest / "answers.jsonl"
    with path.open("x", encoding="utf-8", buffering=1) as f:
        for row in iterator:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return rescore(dest)


def rescore(dest):
    config = json.loads((dest / "config.json").read_bytes())
    rows = read(dest / "answers.jsonl")
    if config["suite"] == "ru":
        selected = {k: r for k, r in corpus().items() if not config["demo"] or k in DEMO}
        result = ru_scores(rows, config["model"], selected)
    else:
        selected = english()
        if config["demo"]:
            uid = next(r["id"] for r in selected if r["group"] == "read")
            selected = [r for r in selected if r["id"] == uid or r["id"] in DEMO]
        result = (paired_scores if config["suite"] == "pair" else en_scores)(rows, selected)
    write(dest / "metrics.json", result)
    print("Results:", dest / "metrics.json")
    return result
