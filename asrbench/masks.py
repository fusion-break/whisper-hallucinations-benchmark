"""Regenerate the VAD masks without using stored ASR responses."""

from collections import Counter

from .audio import chunks, corpus
from .files import REF, prepare, read, write

NAMES = ("webrtc1", "webrtc2", "firered", "marble")


def detector(name, cache):
    if name.startswith("webrtc"):
        from .webrtc import intervals

        return lambda pcm: intervals(pcm, int(name[-1]))
    import numpy as np

    from .detectors import fire_detector, marble_detector

    model = {"firered": fire_detector, "marble": marble_detector}[name](prepare(cache, name))

    def detect(pcm):
        sample = np.frombuffer(pcm, dtype="<i2").copy()
        return [[round(a * 16000), min(len(sample), round(b * 16000))] for a, b in model(sample)]

    return detect


def regenerate(args):
    models = {name: detector(name, args.cache) for name in args.names}
    baseline = {(r["id"], r["window"]): r for r in read(REF / "ru.jsonl.gz")}
    differences, output = Counter(), []
    for uid, clip in corpus().items():
        for i, pcm in enumerate(chunks(clip)):
            orig = baseline.pop((uid, i))
            if orig["samples"] * 2 != len(pcm):
                raise ValueError(f"Unexpected length: {uid}, window {i}")
            result = {name: fn(pcm) for name, fn in models.items()}
            for name, intervals in result.items():
                if not all(0 <= a < b <= orig["samples"] for a, b in intervals):
                    raise ValueError(f"Invalid interval: {name} on {uid}")
                differences[name] += intervals != orig["masks"][name]
            output.append(dict(id=uid, window=i, samples=len(pcm) // 2, masks=result))
    if baseline:
        raise ValueError("Missing windows")
    write(args.output, output)
    print("Windows with changed intervals:", dict(differences))
    print("Mask file:", args.output)
