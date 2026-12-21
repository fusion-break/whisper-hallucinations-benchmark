"""Model adapters. Each call receives one independent mono s16le input."""

import json
import subprocess
import sys
from itertools import islice
from pathlib import Path
from tempfile import TemporaryDirectory

from .files import prepare, whisper


def vosk(folder):
    from vosk import KaldiRecognizer, Model, SetLogLevel

    SetLogLevel(-1)
    model = Model(str(folder))

    def recognize(pcm):
        decoder = KaldiRecognizer(model, 16000)
        phrases = []
        for offset in range(0, len(pcm), 8000):
            if decoder.AcceptWaveform(pcm[offset : offset + 8000]):
                phrases.append(json.loads(decoder.Result())["text"])
        phrases.append(json.loads(decoder.FinalResult())["text"])
        return " ".join(filter(None, phrases))

    return recognize


def tone(folder):
    import numpy as np
    from tone import StreamingCTCPipeline

    model = StreamingCTCPipeline.from_local(folder)

    def recognize(pcm):
        audio = np.frombuffer(pcm, dtype="<i2").astype(np.int32)
        return " ".join(p.text for p in model.forward_offline(audio) if p.text)

    return recognize


def gigaam(folder, device):
    import numpy as np
    import torch

    sys.path.insert(0, str(folder))
    from modeling_gigaam import GigaAMConfig, GigaAMModel

    torch.set_num_threads(2)
    config = GigaAMConfig.from_pretrained(str(folder), local_files_only=True)
    config.name_or_path = str(folder)
    model = GigaAMModel(config)
    weights = torch.load(folder / "pytorch_model.bin", map_location="cpu", weights_only=True)
    model.load_state_dict(weights, strict=True)
    network = model.eval().to(device).model

    @torch.inference_mode()
    def recognize(pcm):
        audio = np.frombuffer(pcm, dtype="<i2").astype(np.float32) / 32768.0
        x = torch.from_numpy(audio).unsqueeze(0).to(device)
        lens = torch.full((1,), x.shape[-1], device=device)
        encoded, length = network(x, lens)
        return network.decoding.decode(network.head, encoded, length)[0]

    return recognize


def whisper_batch(exe, weights, language, inputs):
    # Bound the command line and temporary storage on all platforms.
    stream = iter(inputs)
    while batch := list(islice(stream, 512)):
        yield from whisper_call(exe, weights, language, batch)


def whisper_call(exe, weights, language, inputs):
    with TemporaryDirectory() as tmp:
        names = []
        for i, pcm in enumerate(inputs):
            name = f"{i}.pcm"
            (Path(tmp) / name).write_bytes(pcm)
            names.append(name)
        if not names:
            return
        argv = [exe, weights, language, *names]
        with subprocess.Popen(argv, cwd=tmp, stdout=subprocess.PIPE, encoding="utf-8") as proc:
            for name in names:
                line = proc.stdout.readline()
                if not line:
                    raise RuntimeError(f"Whisper stopped before {name}")
                yield "".join(json.loads(line)["segments"]).strip()
            if proc.stdout.read() or proc.wait():
                raise RuntimeError("Unexpected output or nonzero exit from Whisper")


def load(args):
    if args.model == "whisper":
        exe, weights, sha = whisper(args.cache, args.backend, args.weights)
        return lambda lang, chunks: whisper_batch(exe, weights, lang, chunks), sha
    folder = prepare(args.cache, args.model)
    if args.model == "gigaam":
        recognize = gigaam(folder, args.backend)
    else:
        recognize = {"tone": tone, "vosk": vosk}[args.model](folder)
    return lambda lang, chunks: map(recognize, chunks), None
