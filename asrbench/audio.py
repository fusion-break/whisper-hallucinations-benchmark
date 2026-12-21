"""Decode at the model's native rate before applying the fixed boundaries."""

import hashlib
import json
import math
import subprocess
import wave

from .files import DATA, REF, checked, read


def corpus():
    meta = json.loads((DATA / "ru.json").read_bytes())

    def key(r):
        return hashlib.sha256(f"{meta['seed']}/{r['audio_id']}".encode()).hexdigest()

    return {r["audio_id"]: r for r in sorted(meta["clips"], key=key)}


def english():
    return read(DATA / "en.jsonl")


def windows(row):
    seconds = row["duration_s"]
    return math.ceil(seconds / 24) if seconds > 25 else 1


def samples(entry, rate=16000):
    p = DATA / entry["file"]
    if not p.resolve().is_relative_to(DATA.resolve()):
        raise ValueError("Path outside data directory")
    checked(p, entry["audio_sha256"])
    if p.suffix == ".wav":
        try:
            with wave.open(str(p), "rb") as wav:
                if (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) == (1, 2, rate):
                    return wav.readframes(wav.getnframes())
        except wave.Error:
            pass
    import imageio_ffmpeg

    exe = imageio_ffmpeg.get_ffmpeg_exe()
    return subprocess.check_output(
        [
            exe,
            "-nostdin",
            "-loglevel",
            "error",
            "-i",
            str(p),
            "-ac",
            "1",
            "-ar",
            str(rate),
            "-f",
            "s16le",
            "pipe:1",
        ]
    )


def chunks(clip, rate=16000):
    pcm = samples(clip, rate)
    n = windows(clip)
    step = 24 * rate * 2
    for i in range(n):
        part = pcm[i * step : (i + 1) * step if i + 1 < n else None]
        if not 0 < len(part) <= 25 * rate * 2:
            raise ValueError(clip["file"])
        yield part


def english_pcm(rows):
    previous = None
    for row in rows:
        if previous != row["id"]:
            previous = row["id"]
            pcm = samples(row)
        start = row["window"] * 24 * 32000
        end = start + 24 * 32000 if len(pcm) > 25 * 32000 else len(pcm)
        part = pcm[start:end]
        if hashlib.sha256(part).hexdigest() != row["pcm_sha256"]:
            raise ValueError(f"PCM mismatch: {row['id']}, window {row['window']}")
        yield part


def verify(decode=False):
    ru, en = corpus(), english()
    shared = set(ru) & {r["id"] for r in en}
    if (len(ru), len(en), len(shared)) != (2159, 1742, 342):
        raise ValueError("Unexpected number of recordings")
    hashes = {}
    for r in [*ru.values(), *en]:
        if hashes.setdefault(r["file"], r["audio_sha256"]) != r["audio_sha256"]:
            raise ValueError(r["file"])
    actual = {
        p.relative_to(DATA).as_posix()
        for p in (DATA / "audio").glob("*/*")
        if not p.name.startswith(".")
    }
    if len(hashes) != 3496 or actual != set(hashes):
        raise ValueError("Audio inventory differs from manifests")
    for path, sha in hashes.items():
        checked(DATA / path, sha)
    if decode:
        expected = {(r["id"], r["window"]): r["samples"] for r in read(REF / "ru.jsonl.gz")}
        for uid, clip in ru.items():
            for i, part in enumerate(chunks(clip)):
                if len(part) != 2 * expected.pop((uid, i)):
                    raise ValueError(uid)
        if expected or sum(1 for _ in english_pcm(en)) != len(en):
            raise ValueError("Incomplete PCM check")
    print("Audio verified: 3496 distinct files, 342 shared, 2222 RU / 1742 EN windows")
