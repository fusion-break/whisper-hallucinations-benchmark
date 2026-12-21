import webrtcvad

RATE = 16_000
FRAME = 320
MAX_GAP = 7 * FRAME
MIN_ACTIVE = 5
PAD = 5 * FRAME


def intervals(pcm, mode=1):
    if not pcm or len(pcm) % 2:
        raise ValueError("Invalid mono 16-bit PCM input")
    samples = len(pcm) // 2
    detector = webrtcvad.Vad(mode)
    runs = []
    for start in range(0, samples, FRAME):
        frame = pcm[2 * start : 2 * (start + FRAME)].ljust(2 * FRAME, b"\0")
        if detector.is_speech(frame, RATE):
            end = min(samples, start + FRAME)
            if runs and start - runs[-1][1] <= MAX_GAP:
                runs[-1][1] = end
                runs[-1][2] += 1
            else:
                runs.append([start, end, 1])
    padded = []
    for start, end, active in runs:
        if active < MIN_ACTIVE:
            continue
        start, end = max(0, start - PAD), min(samples, end + PAD)
        if padded and start <= padded[-1][1]:
            padded[-1][1] = max(padded[-1][1], end)
        else:
            padded.append([start, end])
    return padded
