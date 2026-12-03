"""Frozen W120 source segmentation and equality statistic."""

import hashlib
import json
import random
import re
import subprocess
import unicodedata
from collections import Counter
from itertools import chain
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
BOOK = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
EYES_JSON = ROOT / "data/derived/messages.json"
EYES_CSV = ROOT / "data/derived/trigrams.csv"
OUT = ROOT / "results/work/W120"
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
WIDTH = 24
CONTROL_COUNT = 399
CONTROL_SEED = 1200399
PLANT_SEED = 120031
VOWELS = frozenset("aeiouyäöå")
DIPHTHONGS = frozenset("ai ei oi ui yi äi öi ey iy äy öy au eu iu ou".split())
FIRST_NUCLEUS = frozenset(("ie", "uo", "yö"))
WORD = re.compile(r"[a-zåäöšž]+")
HEADING = re.compile(r" {2,4}\w+ runo\s*$", re.IGNORECASE)
ANCHORS = ((1, "sanaisen arkun", 184), (50, "luisten lukkojen sisälle", 23116))
TRANSCRIPTION = (
    "au-kai-sen sa-nai-sen ar-kun",
    "vir-si-lip-pa-han vi-ri-tän",
    "ke-rit-te-len pään ke-räl-tä",
    "luis-ten luk-ko-jen si-säl-le",
    "jost ei pää-se päi-vi-nän-sä",
    "sel-vi-ä si-nä i-kä-nä",
)


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(name, payload):
    path = OUT / name
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path


def words(text):
    text = unicodedata.normalize("NFC", unicodedata.normalize("NFC", text).lower())
    text = text.translate(str.maketrans("", "", "'’ʼ"))
    return tuple(WORD.findall(text))


def syllabify(word):
    """Split at vowel nuclei, passing one available consonant to the next onset."""
    nuclei = []
    index = 0
    while index < len(word):
        if word[index] not in VOWELS:
            index += 1
            continue
        pair = word[index:index + 2]
        double_vowel = len(pair) == 2 and pair[0] == pair[1]
        diphthong = pair in DIPHTHONGS or (not nuclei and pair in FIRST_NUCLEUS)
        end = index + 1 + (double_vowel or diphthong)
        nuclei.append((index, end))
        index = end
    if not nuclei:
        return ()
    cuts = [0]
    for (_, previous_end), (start, _) in zip(nuclei, nuclei[1:]):
        cuts.append(start - (start > previous_end))
    cuts.append(len(word))
    return tuple(word[left:right] for left, right in zip(cuts, cuts[1:]))


def flatten(lines):
    return tuple(chain.from_iterable(lines))


def reusable(opening, closing):
    known = set(opening)
    return sum(syllable in known for syllable in closing)


def source_menu():
    lines = BOOK.read_text(encoding="utf-8-sig").splitlines()
    headings = [index for index, line in enumerate(lines) if HEADING.fullmatch(line)]
    if len(headings) != 50 or lines[headings[0]].strip() != "Ensimmäinen runo":
        raise ValueError("could not establish 50 runo headings")
    end = next(index for index, line in enumerate(lines) if line.startswith("*** END OF"))
    spans = []
    blocked_lines = set()
    for anchor_index, (runo, phrase, expected_number) in enumerate(ANCHORS):
        runo_end = (headings + [end])[runo]
        matches = [index for index in range(headings[runo - 1] + 1, runo_end)
                   if phrase in lines[index].lower()]
        if matches != [expected_number - 1] or matches[0] + 2 >= runo_end:
            raise ValueError(f"anchor location changed in runo {runo}: {matches}")
        index = matches[0]
        raw = tuple(line.strip() for line in lines[index:index + 3])
        manual = tuple(tuple(tuple(word.split("-")) for word in line.split())
                       for line in TRANSCRIPTION[3 * anchor_index:3 * anchor_index + 3])
        rules = tuple(tuple(syllabify(word) for word in words(line)) for line in raw)
        if manual != rules:
            raise ValueError(f"word-level syllabification disagreement in runo {runo}: {rules}")
        token_lines = tuple(map(flatten, rules))
        if tuple(map(len, token_lines)) != (8, 8, 8):
            raise ValueError(f"unexpected target line lengths in runo {runo}")
        spans.append({"runo": runo, "line": index + 1, "text": raw, "syllables": token_lines})
        blocked_lines.update(range(index, index + 3))
    if reusable(*(flatten(span["syllables"]) for span in spans)) < 3:
        raise ValueError("fewer than three reusable target occurrences")

    # Keep physical verse runs intact, including stanza and runo boundaries.
    heading_set = set(headings)
    token_lines = {}
    for index in range(headings[0] + 1, end):
        line = lines[index]
        if index in heading_set or not line.startswith("  ") or not line.strip():
            continue
        pieces = tuple(syllabify(word) for word in words(line))
        if pieces and all(pieces):
            token_lines[index] = flatten(pieces)

    windows = []
    seen = set()
    matched_before_deduplication = 0
    for index in range(headings[0] + 1, end - 2):
        line_numbers = range(index, index + 3)
        if any(line in blocked_lines for line in line_numbers):
            continue
        triple = tuple(token_lines.get(line, ()) for line in line_numbers)
        if tuple(map(len, triple)) != (8, 8, 8):
            continue
        matched_before_deduplication += 1
        if triple in seen:
            continue
        seen.add(triple)
        windows.append((index + 1, triple, flatten(triple)))
    rng = random.Random(CONTROL_SEED)
    controls = []
    chosen = set()
    proposals = 0
    while len(controls) < CONTROL_COUNT and proposals < 1_000_000:
        proposals += 1
        left, right = sorted(rng.sample(range(len(windows)), 2))
        start, opening, opening_units = windows[left]
        stop, closing, closing_units = windows[right]
        overlap_count = reusable(opening_units, closing_units)
        if stop - start < 3 or overlap_count < 3 or (left, right) in chosen:
            continue
        chosen.add((left, right))
        controls.append({"lines": (start, stop), "opening": opening, "closing": closing,
                         "reusable": overlap_count})
    if len(controls) != CONTROL_COUNT:
        raise ValueError(f"inadequate comparison bank of {len(controls)} accepted pairs")
    return {
        "target": spans,
        "controls": controls,
        "source_census": {
            "runo_count": len(headings),
            "tokenized_lines": len(token_lines),
            "matched_windows_before_deduplication": matched_before_deduplication,
            "unique_matched_windows": len(windows),
            "proposals": proposals,
        },
    }


def pattern(items):
    """Canonical first-occurrence sequence, invariant under an injective chart."""
    first = {}
    return tuple(first.setdefault(item, len(first)) for item in items)


def endpoints(body):
    if len(body) < 2 * WIDTH:
        raise ValueError("overlapping endpoints")
    return body[:WIDTH] + body[-WIDTH:]


def score(tokens, bodies, endpoint_patterns=None):
    source_pattern = pattern(tokens)
    if endpoint_patterns is None:
        endpoint_patterns = [pattern(endpoints(body)) for body in bodies]
    fits = [index for index, observed in enumerate(endpoint_patterns) if source_pattern == observed]
    groups = Counter(endpoints(body) for body in {bodies[index] for index in fits})
    return max(groups.values(), default=0), fits


def filler(rng, size, prior):
    result = []
    for _ in range(size):
        draw = rng.randrange(82)
        prior = draw + (draw >= prior)
        result.append(prior)
    return tuple(result)


def plant_packets(tokens):
    rng = random.Random(PLANT_SEED)
    syllabus = tuple(dict.fromkeys(tokens))
    for trial in range(16):
        displacement = (1, 2, 4, 8)[trial % 4]
        chart = dict(zip(syllabus, rng.sample(range(83), len(syllabus))))
        encrypted = tuple(chart[token] for token in tokens)
        opening, closing = encrypted[:WIDTH], encrypted[WIDTH:]
        intact = []
        displaced = []
        for size in LENGTHS:
            for _ in range(256):
                middle = filler(rng, size - 2 * WIDTH, opening[-1])
                if (middle[-1] != closing[0] and middle[-displacement - 1] != closing[0]
                        and middle[-displacement] != closing[-1]):
                    break
            else:
                raise ValueError("synthetic filler cap")
            intact.append(opening + middle + closing)
            displaced.append(opening + middle[:-displacement] + closing + middle[-displacement:])
        yield trial, displacement, chart, tuple(intact), tuple(displaced)
