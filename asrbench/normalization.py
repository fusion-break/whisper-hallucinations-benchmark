"""Word alignment and conservative Russian number normalization."""

import re
import unicodedata
from functools import lru_cache


def tokens(text):
    text = unicodedata.normalize("NFKC", text).casefold().replace("ё", "е")
    return re.findall(r"[^\W_]+", text)


# Keep times, decimals, ranges and signed values intact while identifying
# eligible integer spans. Ineligible spans retain ordinary lexical scoring.
NUMBER_SPAN = re.compile(r"(?<!\w)[+-]?[0-9]+(?:[.,:/–-][0-9]+)*(?:-[а-я]+)?(?!\w)")
INTEGER = re.compile(r"(0|[1-9][0-9]{0,6})(?:-(й|я|е|го|му|м|ую|ой|ая|ое|ым|ом))?")


@lru_cache(maxsize=512)
def spoken_number_forms(span):
    from num2words import num2words

    match = INTEGER.fullmatch(span)
    if not match:
        return set()
    value, ending = match.groups()
    forms = set()
    for case in "ngdaip":
        for gender in ("m", "f", "n"):
            for animate in (False, True):
                form = tuple(
                    tokens(
                        num2words(
                            int(value),
                            lang="ru",
                            to="ordinal" if ending else "cardinal",
                            case=case,
                            gender=gender,
                            animate=animate,
                        )
                    )
                )
                if form and (ending is None or form[-1].endswith(ending)):
                    forms.add(form)
    return forms


def align_number_format(reference, text):
    """Treat an exact spoken form in the alignment as the same numeric value."""
    text = unicodedata.normalize("NFKC", text).casefold().replace("ё", "е")
    hypothesis = []
    alternatives = {}
    cursor = 0
    for match in NUMBER_SPAN.finditer(text):
        hypothesis.extend(tokens(text[cursor : match.start()]))
        start = len(hypothesis)
        hypothesis.extend(tokens(match[0]))
        forms = spoken_number_forms(match[0])
        if forms:
            alternatives[len(hypothesis)] = start, forms
        cursor = match.end()
    hypothesis.extend(tokens(text[cursor:]))
    if not alternatives:
        return hypothesis, 0

    # Choose a monotonic alignment with the fewest word edits. Resolve ties
    # toward fewer numeric rewrites to keep the adjustment conservative.
    width = len(hypothesis) + 1
    previous = [(j, ()) for j in range(width)]
    history = [previous]
    for i, ref in enumerate(reference, 1):
        current = [(i, ())]
        for j, hyp in enumerate(hypothesis, 1):
            candidates = [
                (previous[j - 1][0] + (ref != hyp), previous[j - 1][1]),
                (previous[j][0] + 1, previous[j][1]),
                (current[j - 1][0] + 1, current[j - 1][1]),
            ]
            if j in alternatives:
                start, forms = alternatives[j]
                for form in sorted(forms):
                    n = len(form)
                    if n <= i and tuple(reference[i - n : i]) == form:
                        cost, rewrites = history[i - n][start]
                        candidates.append((cost, (*rewrites, (start, j, form))))
            current.append(min(candidates, key=lambda option: (option[0], len(option[1]))))
        previous = current
        history.append(current)
    _, rewrites = previous[-1]
    for start, end, form in reversed(rewrites):
        hypothesis[start:end] = form
    return hypothesis, len(rewrites)


def edits(reference, hypothesis):
    """Return substitutions, deletions and insertions for an optimal alignment."""
    previous = [(j, 0, 0, j) for j in range(len(hypothesis) + 1)]
    for i, ref in enumerate(reference, 1):
        current = [(i, 0, i, 0)]
        for j, hyp in enumerate(hypothesis, 1):
            distance, sub, delete, insert = previous[j - 1]
            if ref == hyp:
                current.append(previous[j - 1])
                continue
            substitution = (distance + 1, sub + 1, delete, insert)
            distance, sub, delete, insert = previous[j]
            deletion = (distance + 1, sub, delete + 1, insert)
            distance, sub, delete, insert = current[j - 1]
            insertion = (distance + 1, sub, delete, insert + 1)
            current.append(min((substitution, deletion, insertion), key=lambda edit: edit[0]))
        previous = current
    return previous[-1][1:]
