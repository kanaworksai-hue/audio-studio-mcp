"""Japanese reading normalization and duration-aware continuation planning."""
from __future__ import annotations

import math
import re

from .irodori.text_normalization import SCOPED_ANNOTATION_TAGS, normalize_text

_TOKEN = re.compile(r"\[[^\[\]]*\]|</?[a-zA-Z]+>|.", re.DOTALL)
_SENTENCE_END = set("。！？!?…")
_CLOSERS = set("」』”’）】")
# Irodori fits a continuation's history and target into one 60 s training clip,
# and that history must still match original_text. Its duration predictor also
# runs short on continuations, which then stop mid-sentence and leave the rest to
# the next piece. Pieces up to 24 s, given 1.2x their predicted length, keep any
# history and target within 60 s.
CHUNK_SECONDS = 24
CONTINUATION_STRETCH = 1.2


def normalize_reading(text: str) -> str:
    # Expand ruby before upstream NFKC removes its delimiters.
    text = re.sub(r"[｜|][^｜|《》\n]+《([^《》\n]+)》", r"\1", text)
    text = re.sub(r"[¥￥]\s*([0-9０-９][0-9０-９,，]*(?:[.．][0-9０-９]+)?)", r"\1円", text)
    return normalize_text(re.sub("ｗ+", "", text).strip(), preserve_tags=True).strip()


def _paragraphs(text: str):
    """Unbreakable units, grouped into sentences and then paragraphs."""
    paragraph, sentence, scoped, stack = [], [], [], []
    end = False
    for match in _TOKEN.finditer(text):
        token = match.group()
        if not stack and token == "\n":
            if sentence:
                paragraph.append(sentence)
            if paragraph:
                yield paragraph
            paragraph, sentence, end = [], [], False
            continue
        if end and not stack and token not in _CLOSERS | _SENTENCE_END:
            paragraph.append(sentence)
            sentence, end = [], False
        if token.startswith("<") and token.endswith(">"):
            name = token.strip("</>")
            if name not in SCOPED_ANNOTATION_TAGS:
                raise ValueError(f"Unsupported scope {token}.")
            scoped.append(token)
            if token.startswith("</"):
                if not stack or stack.pop() != name:
                    raise ValueError(f"Unmatched scope {token}.")
                if not stack:
                    sentence.append("".join(scoped))
                    end = bool(re.search(r"[。！？!?…][」』]?(?:</[a-z]+>)+$", sentence[-1]))
                    scoped = []
            else:
                stack.append(name)
        elif stack:
            scoped.append(token)
        else:
            sentence.append(token)
            end = token in _SENTENCE_END or (end and token in _CLOSERS)
    if stack:
        raise ValueError(f"Unclosed scope <{stack[-1]}>.")
    if sentence:
        paragraph.append(sentence)
    if paragraph:
        yield paragraph


def segments(text, predict):
    """First sentence on its own, then the rest of each paragraph in pieces of at
    most CHUNK_SECONDS, preferring punctuation and intact tags."""
    if not text.strip():
        raise ValueError("Speech text is empty after reading normalization.")
    cache = {}

    def seconds(part):
        if part not in cache:
            try:
                value = float(predict(part))
            except ValueError as exc:
                # Both backends reject transcripts beyond the tokenizer limit.
                message = str(exc).lower()
                if "text" not in message or "tokens" not in message:
                    raise
                value = math.inf
            if math.isnan(value) or value <= 0:
                raise ValueError("Invalid speech duration prediction.")
            cache[part] = value
        return cache[part]

    first = True
    for paragraph in _paragraphs(text):
        groups = []
        if first:
            groups.append(paragraph.pop(0))
            first = False
        if paragraph:
            groups.append([unit for sentence in paragraph for unit in sentence])
        for units in groups:
            part = "".join(units).strip()
            if not part:
                continue
            if seconds(part) <= CHUNK_SECONDS:
                yield part
                continue
            while units:
                low, high = 0, len(units)
                while low < high:
                    mid = (low + high + 1) // 2
                    candidate = "".join(units[:mid]).strip()
                    if not candidate or seconds(candidate) <= CHUNK_SECONDS:
                        low = mid
                    else:
                        high = mid - 1
                if not low:
                    raise ValueError(f"out_of_range: indivisible speech span predicts "
                                     f"{seconds(units[0]):.1f} s (chunk limit {CHUNK_SECONDS} s).")
                cut = low
                if low != len(units):
                    for i in range(low, low // 2, -1):
                        if units[i - 1] in _SENTENCE_END | set("、,;； "):
                            cut = i
                            break
                part = "".join(units[:cut]).strip()
                if part:
                    yield part
                units = units[cut:]
