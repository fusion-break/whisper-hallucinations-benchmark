"""Experiment inputs and versioned model assets."""

import gzip
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
REF = ROOT / "reference"
ASSETS = json.loads((ROOT / "assets.json").read_bytes())
Q4 = {
    "original": "e002bafb9831c78dcee921e152611fb7e4d9c70d60f9eb46401783d3f861e7c3",
    "english": "29001d978635a424973a3b53dffe939ea8a610e527b05294c7fa000e78209210",
}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".part")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def checked(path, expected):
    if digest(path) != expected:
        raise ValueError(f"SHA-256 mismatch: {path}")
    return path


def fetch(cache, name):
    spec = ASSETS[name]
    dst = cache / name
    if not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        print(f"Downloading {name}", file=sys.stderr, flush=True)
        tmp = dst.with_suffix(dst.suffix + ".part")
        for attempt in range(3):
            try:
                headers = {"User-Agent": "asr-benchmark/1.0"}
                if tmp.exists():
                    headers["Range"] = f"bytes={tmp.stat().st_size}-"
                request = urllib.request.Request(spec["url"], headers=headers)
                with urllib.request.urlopen(request, timeout=180) as response:
                    mode = "ab" if response.status == 206 else "wb"
                    with tmp.open(mode) as f:
                        shutil.copyfileobj(response, f, 1024 * 1024)
                if digest(tmp) == spec["sha256"]:
                    tmp.replace(dst)
                    return dst
                if attempt == 2:
                    raise ValueError(f"Incomplete or changed file: {name}")
            except urllib.error.HTTPError as exc:
                if exc.code == 416:
                    if tmp.exists() and digest(tmp) == spec["sha256"]:
                        tmp.replace(dst)
                        return dst
                    tmp.unlink(missing_ok=True)
                elif exc.code < 500 or attempt == 2:
                    raise
            except (OSError, EOFError):
                if attempt == 2:
                    raise
    if not dst.is_file():
        raise ValueError(f"Download failed: {name}")
    return checked(dst, spec["sha256"])


def unpack(archive, target, prefix=""):
    """Only extract regular files from verified model archives."""
    if (target / ".complete").exists():
        return target
    target.mkdir(parents=True, exist_ok=True)
    if archive.suffix == ".zip":
        with zipfile.ZipFile(archive) as z:
            for item in z.infolist():
                if not item.is_dir():
                    copy_member(target, item.filename, z.open(item))
    else:
        with tarfile.open(archive) as t:
            for item in t:
                if item.isfile() and "/".join(Path(item.name).parts[1:]).startswith(prefix):
                    copy_member(target, item.name, t.extractfile(item))
    (target / ".complete").touch()
    return target


def copy_member(target, name, stream):
    dst = target.joinpath(*Path(name).parts[1:])
    with stream:
        if not dst.resolve().is_relative_to(target.resolve()):
            raise ValueError(f"Invalid member: {name}")
        dst.parent.mkdir(parents=True, exist_ok=True)
        with dst.open("wb") as out:
            shutil.copyfileobj(stream, out)


def prepare(cache, model):
    for name in ASSETS:
        if name.startswith(model + "/"):
            fetch(cache, name)
    folder = cache / model
    if model == "tone":
        pkg = unpack(folder / "source.tar.gz", folder / "source", "tone/")
        sys.path.insert(0, str(pkg))
    if model == "vosk":
        return unpack(folder / "vosk-model-ru-0.42.zip", folder / "model")
    return folder


def whisper(cache, backend, weights=None):
    src = unpack(fetch(cache, "whisper/source.tar.gz"), cache / "whisper" / "engine")
    build = cache / "whisper" / backend
    cmake = shutil.which("cmake") or str(Path(sys.executable).parent / "cmake")
    common = [
        "-DCMAKE_BUILD_TYPE=Release",
        "-DGGML_CUDA=" + ("ON" if backend == "cuda" else "OFF"),
        "-DGGML_METAL=" + ("ON" if backend == "metal" else "OFF"),
    ]
    subprocess.run(
        [cmake, "-S", ROOT / "native", "-B", build, f"-DENGINE_DIR={src}", *common], check=True
    )
    subprocess.run(
        [
            cmake,
            "--build",
            build,
            "--config",
            "Release",
            "--parallel",
            "4",
            "--target",
            "whisper-pcm",
            "whisper-quantize",
        ],
        check=True,
    )

    def binary(name):
        exe = name + (".exe" if os.name == "nt" else "")
        return next((build / "bin").rglob(exe))

    if weights is not None:
        weights = weights.resolve()
    if weights is None:
        weights = cache / "whisper" / "ggml-large-v3-q4_0.bin"
        signature = weights.with_suffix(".sha256")
        if not weights.exists():
            source = fetch(cache, "whisper/ggml-large-v3.bin")
            tmp = weights.with_suffix(".part")
            subprocess.run([binary("whisper-quantize"), source, tmp, "q4_0"], check=True)
            tmp.replace(weights)
            signature.write_text(digest(weights), encoding="ascii")
        if signature.exists():
            checked(weights, signature.read_text(encoding="ascii").strip())
    sha = digest(weights)
    if sha not in Q4.values() and not (
        weights == cache / "whisper" / "ggml-large-v3-q4_0.bin"
        and weights.with_suffix(".sha256").exists()
    ):
        raise ValueError(
            "Expected one of the two recorded Q4_0 weights or a local verified quantization"
        )
    print(f"Whisper weights: {sha}", file=sys.stderr)
    return binary("whisper-pcm"), weights, sha
