"""Produce whole-window speech masks for two VAD configurations."""

import io
import sys
import tarfile

import numpy as np

RATE = 16_000


def fire_detector(root):
    sys.path.insert(0, str(root))
    import onnxruntime as ort
    from fireredvad.core.audio_feat import AudioFeat
    from fireredvad.core.vad_postprocessor import VadPostprocessor

    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    options.inter_op_num_threads = 1
    model = ort.InferenceSession(
        str(root / "fireredvad_vad.onnx"), options, providers=["CPUExecutionProvider"]
    )
    features = AudioFeat(str(root / "cmvn.ark"))
    post = VadPostprocessor(5, 0.4, 20, 2000, 20, 0, 0)
    (input_info,) = model.get_inputs()

    def detect(pcm):
        feat, seconds = features.extract((pcm, RATE))
        if not len(feat):
            return []
        (probs,) = model.run(None, {input_info.name: feat.numpy()[None, :, :]})
        probs = probs.reshape(-1)
        if len(probs) != len(feat) or not np.all((probs >= 0) & (probs <= 1)):
            raise ValueError("Unexpected FireRedVAD output")
        return post.decision_to_segment(post.process(probs.tolist()), seconds)

    return detect


def marble_detector(root):
    import onnx
    import onnxruntime as ort
    import torch
    from onnx import numpy_helper

    from .nemo_post import binarization, filtering

    # The ONNX artifact includes the NVIDIA architecture and separate frontend.
    # Check un-fused tensors against NVIDIA's hash-verified checkpoint.
    network_path = root / "frame_vad_multilingual_marblenet_v2.0.onnx"
    frontend_path = root / "preprocessor.onnx"
    with tarfile.open(root / "frame_vad_multilingual_marblenet_v2.0.nemo") as archive:
        state = torch.load(
            io.BytesIO(archive.extractfile("./model_weights.ckpt").read()),
            map_location="cpu",
            weights_only=True,
        )
    model_arrays = [
        numpy_helper.to_array(tensor)
        for tensor in onnx.load(network_path).graph.initializer
        if len(tensor.dims) > 0
    ]
    matches = 0
    for name, weight in state.items():
        if name.startswith(("encoder.", "decoder.")) and weight.ndim >= 2:
            array = weight.numpy()
            variants = (array, array.T) if array.ndim == 2 else (array,)
            if any(
                np.array_equal(actual, variant) for actual in model_arrays for variant in variants
            ):
                matches += 1
    if matches < 5:
        raise ValueError(f"Unexpected MarbleNet weights: only {matches} exact unfused tensors")
    print("MarbleNet checkpoint parity check:", matches, "exact unfused tensors", flush=True)

    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    options.inter_op_num_threads = 1
    frontend = ort.InferenceSession(str(frontend_path), options, providers=["CPUExecutionProvider"])
    model = ort.InferenceSession(str(network_path), options, providers=["CPUExecutionProvider"])
    parameters = {
        "onset": 0.3,
        "offset": 0.3,
        "pad_onset": 0.2,
        "pad_offset": 0.2,
        "min_duration_on": 0.2,
        "min_duration_off": 0.2,
        "filter_speech_first": 1.0,
        "frame_length_in_sec": 0.02,
    }
    torch.set_num_threads(2)

    def detect(pcm):
        samples = pcm.astype(np.float32)[None, :] / 32768
        features, length = frontend.run(
            None, {"audio": samples, "audio_length": np.array([len(pcm)], dtype=np.int64)}
        )
        (probabilities,) = model.run(
            None, {"processed_signal": features, "processed_signal_length": length}
        )
        probabilities = probabilities.reshape(-1)
        if abs(len(probabilities) - len(pcm) / 320) > 2 or not np.all(
            (probabilities >= 0) & (probabilities <= 1)
        ):
            raise ValueError("Unexpected MarbleNet output")
        # Match the official CLI frame files, which retain four decimal places.
        sequence = torch.from_numpy(np.round(probabilities, 4))
        segments = filtering(binarization(sequence, parameters), parameters)
        return sorted(segments.tolist())

    return detect
