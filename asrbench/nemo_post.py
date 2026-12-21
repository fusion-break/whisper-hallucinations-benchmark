# Copyright (c) 2020, NVIDIA CORPORATION.  All rights reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

# Adapted from NeMo 2.3.0. Retained six VAD functions, omitted JIT decorators.
# https://raw.githubusercontent.com/NVIDIA/NeMo/v2.3.0/nemo/collections/asr/parts/utils/vad_utils.py

import torch


def merge_overlap_segment(segments: torch.Tensor) -> torch.Tensor:
    if (
        segments.shape == torch.Size([0])
        or segments.shape == torch.Size([0, 2])
        or segments.shape == torch.Size([1, 2])
    ):
        return segments
    segments = segments[segments[:, 0].sort()[1]]
    merge_boundary = segments[:-1, 1] >= segments[1:, 0]
    head_padded = torch.nn.functional.pad(merge_boundary, [1, 0], mode="constant", value=0.0)
    head = segments[~head_padded, 0]
    tail_padded = torch.nn.functional.pad(merge_boundary, [0, 1], mode="constant", value=0.0)
    tail = segments[~tail_padded, 1]
    merged = torch.stack((head, tail), dim=1)
    return merged


def filter_short_segments(segments: torch.Tensor, threshold: float) -> torch.Tensor:
    return segments[segments[:, 1] - segments[:, 0] >= threshold]


def binarization(sequence: torch.Tensor, per_args: dict[str, float]) -> torch.Tensor:
    frame_length_in_sec = per_args.get("frame_length_in_sec", 0.01)
    onset = per_args.get("onset", 0.5)
    offset = per_args.get("offset", 0.5)
    pad_onset = per_args.get("pad_onset", 0.0)
    pad_offset = per_args.get("pad_offset", 0.0)
    speech = False
    start = 0.0
    i = 0
    speech_segments = torch.empty(0)
    for i in range(0, len(sequence)):
        if speech:
            if sequence[i] < offset:
                if i * frame_length_in_sec + pad_offset > max(0, start - pad_onset):
                    new_seg = torch.tensor(
                        [max(0, start - pad_onset), i * frame_length_in_sec + pad_offset]
                    ).unsqueeze(0)
                    speech_segments = torch.cat((speech_segments, new_seg), 0)
                start = i * frame_length_in_sec
                speech = False
        elif sequence[i] > onset:
            start = i * frame_length_in_sec
            speech = True
    if speech:
        new_seg = torch.tensor(
            [max(0, start - pad_onset), i * frame_length_in_sec + pad_offset]
        ).unsqueeze(0)
        speech_segments = torch.cat((speech_segments, new_seg), 0)
    speech_segments = merge_overlap_segment(speech_segments)
    return speech_segments


def remove_segments(
    original_segments: torch.Tensor, to_be_removed_segments: torch.Tensor
) -> torch.Tensor:
    for y in to_be_removed_segments:
        original_segments = original_segments[original_segments.eq(y).all(dim=1).logical_not()]
    return original_segments


def get_gap_segments(segments: torch.Tensor) -> torch.Tensor:
    segments = segments[segments[:, 0].sort()[1]]
    return torch.column_stack((segments[:-1, 1], segments[1:, 0]))


def filtering(speech_segments: torch.Tensor, per_args: dict[str, float]) -> torch.Tensor:
    if speech_segments.shape == torch.Size([0]):
        return speech_segments
    min_duration_on = per_args.get("min_duration_on", 0.0)
    min_duration_off = per_args.get("min_duration_off", 0.0)
    filter_speech_first = per_args.get("filter_speech_first", 1.0)
    if filter_speech_first == 1.0:
        if min_duration_on > 0.0:
            speech_segments = filter_short_segments(speech_segments, min_duration_on)
        if min_duration_off > 0.0:
            non_speech_segments = get_gap_segments(speech_segments)
            short_non_speech_segments = remove_segments(
                non_speech_segments, filter_short_segments(non_speech_segments, min_duration_off)
            )
            speech_segments = torch.cat((speech_segments, short_non_speech_segments), 0)
            speech_segments = merge_overlap_segment(speech_segments)
    else:
        if min_duration_off > 0.0:
            non_speech_segments = get_gap_segments(speech_segments)
            short_non_speech_segments = remove_segments(
                non_speech_segments, filter_short_segments(non_speech_segments, min_duration_off)
            )
            speech_segments = torch.cat((speech_segments, short_non_speech_segments), 0)
            speech_segments = merge_overlap_segment(speech_segments)
        if min_duration_on > 0.0:
            speech_segments = filter_short_segments(speech_segments, min_duration_on)
    return speech_segments
