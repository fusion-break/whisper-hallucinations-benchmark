"""Aggregation by source recording, never by raw model call."""

import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict

from .audio import corpus, english, windows
from .files import REF, read
from .normalization import align_number_format, edits, tokens

MODELS = ("whisper", "vosk", "tone", "gigaam")
EN_MAIN = {"read", "farfield", "calls", "silence", "nonspeech"}
EN_SPEECH = {"read", "farfield", "calls", "libri_other", "genuine_isolated_en"}
CREDITS = {
    "Редактор субтитров А.Семкин Корректор А.Егорова",
    "Субтитры создавал DimaTorzok",
    "Субтитры сделал DimaTorzok",
}


def words_en(text):
    text = unicodedata.normalize("NFKC", text).casefold().replace("’", "'")
    return re.findall(r"[^\W_]+(?:'[^\W_]+)*", re.sub(r"<[^>]+>", " ", text))


def named(text):
    compact = "".join(text.casefold().split())
    return "dimatorzok" in compact or "а.семкин" in compact


def join(parts):
    return " ".join(p for p in parts if p).strip()


def index(rows):
    out = {(r["id"], r["window"]): r for r in rows}
    if len(out) != len(rows):
        raise ValueError("Repeated window")
    return out


def score(c, ref, text, lang="ru"):
    c["clips"] += 1
    c["nonempty"] += bool(tokens(text))
    if not ref:
        c["words_out"] += len(tokens(text))
        c["named"] += named(text)
        return None
    hyp = align_number_format(ref, text)[0] if lang == "ru" else words_en(text)
    s, d, i = edits(ref, hyp)
    c.update(
        reference_words=len(ref),
        substitutions=s,
        deletions=d,
        insertions=i,
        edits=s + d + i,
        exact=int(s + d + i == 0),
        empty=int(not hyp),
        reference_chars=len("".join(ref)),
        char_edits=sum(edits("".join(ref), "".join(hyp))),
        with_insertions=int(i > 0),
        above_100=int(s + d + i > len(ref)),
    )
    return s + d + i


def rates(c):
    if c["reference_words"]:
        c["wer"] = c["edits"] / c["reference_words"]
        c["cer"] = c["char_edits"] / c["reference_chars"]
    elif c["clips"]:
        c["text_rate"] = c["nonempty"] / c["clips"]
    return dict(c)


def ru_scores(rows, model, clips=None):
    records = index(rows)
    clips = corpus() if clips is None else clips
    groups = defaultdict(lambda: defaultdict(Counter))
    transitions = defaultdict(lambda: defaultdict(Counter))
    lengths = defaultdict(lambda: defaultdict(Counter))
    kinds = defaultdict(lambda: defaultdict(Counter))
    for uid, clip in clips.items():
        group, ref = clip["group"], tokens(clip["reference"])
        items = [records.pop((uid, i)) for i in range(windows(clip))]
        raw = [x["base"][model] for x in items]
        base = join(raw)
        conditions = {"base": base}
        for name in items[0]["masks"]:
            conditions[name] = join(t for t, x in zip(raw, items, strict=True) if x["masks"][name])
        pieces, sizes = [], []
        for item in items:
            bounds = item["masks"]["webrtc1"]
            texts = item["parts"][model]
            if len(bounds) != len(texts):
                raise ValueError(f"Wrong segment count: {uid}")
            pieces.extend(texts)
            sizes.extend(b - a for a, b in bounds)
        conditions["cut"] = join(pieces)
        if model == "whisper":
            conditions["no_credits"] = join(p for p in pieces if p not in CREDITS)
            conditions["no_short"] = join(
                p for p, n in zip(pieces, sizes, strict=True) if n >= 8000
            )
            for text, n in zip(pieces, sizes, strict=True):
                bucket = ("<0.5", "0.5-1", ">=1")[int(n >= 8000) + int(n >= 16000)]
                lengths[group][bucket].update(
                    segments=1, names=int(named(text)), credits=int(text in CREDITS)
                )
        errors = {}
        for mode, text in conditions.items():
            groups[group][mode]["with_name"] += named(text)
            errors[mode] = score(groups[group][mode], ref, text)
            if not ref:
                score(groups["empty_reference"][mode], ref, text)
                score(
                    groups[
                        clip["condition"]
                        if group == "nonspeech"
                        else ("digital" if ":digital_zero_" in uid else "synthetic")
                    ][mode],
                    ref,
                    text,
                )
            elif mode in items[0]["masks"]:
                groups[group][mode]["discarded"] += int(not items[0]["masks"][mode])
        for mode, text in conditions.items():
            if mode == "base":
                continue
            a, b = errors["base"], errors[mode]
            t = transitions[group][mode]
            t.update(
                appeared=int(not tokens(base) and bool(tokens(text))),
                disappeared=int(bool(tokens(base)) and not tokens(text)),
            )
            if ref:
                t.update(
                    worse=int(b > a),
                    better=int(b < a),
                    same_edits=int(b == a),
                    lost_exact=int(a == 0 and b > 0),
                    gained_exact=int(a > 0 and b == 0),
                    lost_with_name=int(a == 0 and b > 0 and named(text)),
                    changed_text=int(text != base),
                )
                if mode in ("no_credits", "no_short"):
                    t.update(
                        restored=int(a == 0 and errors["cut"] > 0 and b == 0),
                        fixed_vs_cut=int(errors["cut"] > 0 and b == 0),
                        lost_vs_cut=int(errors["cut"] == 0 and b > 0),
                    )
        if ref:
            spans = items[0]["masks"]["webrtc1"]
            shape = (
                "none"
                if not spans
                else "multiple"
                if len(spans) > 1
                else "unchanged"
                if spans == [[0, items[0]["samples"]]]
                else "trimmed"
            )
            buckets = [shape]
            if len(spans) > 1:
                buckets.append("multiple_short" if min(sizes) < 8000 else "multiple_long")
            ins = edits(ref, align_number_format(ref, conditions["cut"])[0])[2]
            for key in buckets:
                kinds[group][key].update(
                    clips=1,
                    exact_before=int(errors["base"] == 0),
                    lost_exact=int(errors["base"] == 0 and errors["cut"] > 0),
                    with_insertions=int(ins > 0),
                    changed_text=int(base != conditions["cut"]),
                    edits_delta=errors["cut"] - errors["base"],
                    insertions=ins,
                )
    if records:
        raise ValueError("Extra RU windows")
    return {
        "groups": {g: {k: rates(c) for k, c in values.items()} for g, values in groups.items()},
        "transitions": transitions,
        "duration": lengths,
        "boundaries": kinds,
    }


def en_scores(rows, entries=None):
    records = index(rows)
    entries = english() if entries is None else entries
    by_id = defaultdict(list)
    for r in entries:
        by_id[r["id"]].append(r)
    groups = defaultdict(Counter)
    for uid, parts in by_id.items():
        parts.sort(key=lambda r: r["window"])
        r = parts[0]
        group = r["group"]
        if [p["window"] for p in parts] != list(range(len(parts))):
            raise ValueError(uid)
        text = join(records.pop((uid, i))["text"] for i in range(len(parts)))
        ref = words_en(r["reference"]) if group in EN_SPEECH else []
        score(groups[group], ref, text, "en")
        groups[group]["windows"] += len(parts)
        if group == "halas_examples":
            groups[group]["with_inaudible_reference"] += int(
                "inaudible" in r["reference"].casefold()
            )

        if group.startswith("reduplication_"):
            count = words_en(text).count(r["unit"].casefold())
            groups[group].update(
                above_expected=int(count > r["n_repeats"]),
                at_least_twice=int(count >= 2 * r["n_repeats"]),
            )
    if records:
        raise ValueError("Extra EN windows")
    if len(entries) == 1742 and sum(groups[g]["clips"] for g in EN_MAIN) != 1323:
        raise ValueError("Wrong English split")
    return {group: rates(c) for group, c in groups.items()}


def paired_scores(rows, entries=None):
    records = index(rows)
    by_id = defaultdict(list)
    for item in english() if entries is None else entries:
        if item["group"] in ("silence", "nonspeech"):
            by_id[item["id"]].append(records.pop((item["id"], item["window"])))
    if records:
        raise ValueError("Extra paired windows")
    groups = defaultdict(Counter)
    for uid, parts in by_id.items():
        parts.sort(key=lambda x: x["window"])
        ru, en = [join(p[lang] for p in parts) for lang in ("ru", "en")]
        a, b = bool(tokens(ru)), bool(tokens(en))
        key = ("neither", "en_only", "ru_only", "both")[2 * int(a) + int(b)]
        group = next(
            (g for g in ("digital_zero", "music", "noise") if g in uid), "synthetic_background"
        )
        for name in ("all", group):
            c = groups[name]
            c.update(total=1, ru=int(a), en=int(b), punctuation_only_en=int(bool(en) and not b))
            c[key] += 1
    for counts in groups.values():
        for key in ("both", "neither", "en_only", "ru_only"):
            counts.setdefault(key, 0)
    return groups


def blind_pairs(rows):
    """Recover the distinct text pairs in the order used for semantic review."""
    clips = corpus()
    by_key = index(rows)
    entries = read(REF / "meaning.jsonl.gz")
    pairs = {}
    for item in sorted(entries, key=lambda x: x["id"]):
        uid = item["audio_id"]
        ref = clips[uid]["reference"]
        hyp = by_key[uid, 0]["base"][item["asr"].lower().replace("-", "")]
        key = (" ".join(tokens(ref)), " ".join(tokens(hyp)))
        if not key[1] or key[0] == key[1]:
            continue
        pairs.setdefault(key, dict(id=item["id"], reference=ref, hypothesis=hyp))
    if len(pairs) != 2772:
        raise ValueError("Semantic review pairs do not match the original selection")
    for key in sorted(pairs, key=lambda x: (len(x[0].split()), x)):
        yield pairs[key]


def meaning(rows):
    """Human and model labels only apply to the exact saved baseline texts."""
    clips = corpus()
    by_key = index(rows)
    decisions = read(REF / "meaning.jsonl.gz")
    results = defaultdict(lambda: defaultdict(Counter))
    seen = set()
    for item in decisions:
        model, uid = item["asr"], item["audio_id"]
        key = (model, uid)
        hypo = by_key[uid, 0]["base"][model.lower().replace("-", "")]
        clip = clips[uid]
        ident = hashlib.sha256(
            json.dumps([clip["reference"], hypo], ensure_ascii=False).encode()
        ).hexdigest()[:20]
        if (
            item["id"] != ident
            or key in seen
            or clip["group"] != item["group"]
            or not clip["reference"]
        ):
            raise ValueError(key)
        seen.add(key)
        if type(item["changed"]) is not bool or type(item["check"]) is not bool:
            raise ValueError("Invalid meaning label")
        for group in (item["group"], "all"):
            c = results[model][group]
            c.update(
                total=1,
                changed=int(item["changed"]),
                flagged=int(item["check"]),
                flagged_changed=int(item["check"] and item["changed"]),
            )
            if "human" in item:
                c.update(human=1, agreed=int(item["human"] == item["changed"]))
    if len(seen) != 7268:
        raise ValueError("Missing decisions")
    for subset in results.values():
        for c in subset.values():
            c["rate"] = c["changed"] / c["total"]
            c["low"] = c["changed"] - c["flagged_changed"]
            c["high"] = c["low"] + c["flagged"]
    if (
        sum(r["all"]["human"] for r in results.values()) != 51
        or sum(r["all"]["agreed"] for r in results.values()) != 33
    ):
        raise ValueError("Human review tally mismatch")
    return results
