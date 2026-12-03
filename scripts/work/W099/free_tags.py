"""Compare deterministic tags and W072 free tags on identical observations."""

import itertools
import json
import random
import time
from collections import Counter, defaultdict
from dataclasses import asdict

from model import OVERLAP, RESULTS, W012, WINDOWS, Index, chart, pattern, tagged, verse_menu
from model import write_receipt
from audit import audit_body, induced_bijection
from paired import ARMS
from replay import reverse_capacity

EXPECTED_STRICT = {"EN": 155, "FI": 31}
BYTE_BITS = tuple(tuple(i for i in range(8) if b & (1 << i)) for b in range(256))


class FreeView:
    """Precompute which plaintext slices agree on each pair of positions."""

    def __init__(self, strings, span):
        self.strings = strings
        self.texts = tuple(source[span] for source in strings)
        width = span.stop - span.start
        self.byte_length = (len(strings) + 7) // 8
        buffers = {pair: bytearray(self.byte_length)
                   for pair in itertools.combinations(range(width), 2)}
        self.overfull = []
        for i, text in enumerate(self.texts):
            slot, remainder = divmod(i, 8)
            flag = 1 << remainder
            seen = defaultdict(list)
            for position, letter in enumerate(text):
                for before in seen[letter]:
                    buffers[before, position][slot] |= flag
                seen[letter].append(position)
            self.overfull.append(tuple(
                (letter, len(sites) - 3) for letter, sites in seen.items() if len(sites) > 3
            ))
        self.matches = {k: int.from_bytes(mask, "little") for k, mask in buffers.items()}
        self.all_bits = (1 << len(strings)) - 1

    def lookup(self, window):
        repeats = tuple((anchor, i) for i, anchor in enumerate(pattern(window)) if i != anchor)
        eligible = self.all_bits
        for pair in repeats:
            eligible &= self.matches[pair]
            if not eligible:
                return set()
        repeated_sites = tuple(i for _, i in repeats)
        hits = set()
        for slot, mask in enumerate(eligible.to_bytes(self.byte_length, "little")):
            for bit in BYTE_BITS[mask]:
                row = slot * 8 + bit
                text = self.texts[row]
                if all(
                    sum(text[i] == letter for i in repeated_sites) >= needed
                    for letter, needed in self.overfull[row]
                ):
                    hits.add(self.strings[row])
        return hits

    def brute(self, window):
        return {
            source for source, text in zip(self.strings, self.texts)
            if reverse_capacity(text, window)
        }


def audit_tiny():
    tests = 0
    for left in range(5):
        for right in range(5):
            for linked in range(min(left, right) + 1):
                exists = any(
                    a[:linked] == b[:linked]
                    for a in itertools.permutations(range(3), left)
                    for b in itertools.permutations(range(3), right)
                )
                assert exists == (max(left, right) <= 3)
                tests += 1
    return tests


def audit_completion(source, windows, overlap):
    """Construct two partial charts and verify one compatible latent source copy."""
    texts = [source[span] for span in WINDOWS]
    chart_types = []
    for side, (text, glyphs) in enumerate(zip(texts, windows)):
        names = {}
        used = defaultdict(set)
        if side == 1:
            names.update({right: chart_types[0][left] for left, right in overlap.items()})
            for letter, tag in names.values():
                used[letter].add(tag)
        for letter, glyph in zip(text, glyphs):
            if glyph not in names:
                tag = min(set(range(3)) - used[letter])
                names[glyph] = letter, tag
                used[letter].add(tag)
        types = tuple(names[glyph] for glyph in glyphs)
        assert "".join(letter for letter, _ in types) == text
        tags = tuple(tag for _, tag in types)
        chart = {item: label for label, item in names.items()}
        audit_body(text, tuple(glyphs), chart, tags)
        chart_types.append(names)
    left, right = [
        tuple(bijection[glyph] for glyph in glyphs[span])
        for glyphs, span, bijection in zip(windows, OVERLAP, chart_types)
    ]
    assert left == right


def evaluate(truth, windows, index, views, brute=False):
    local = [view.lookup(window) for view, window in zip(views, windows)]
    if brute:
        assert all(
            hits == view.brute(window)
            for hits, view, window in zip(local, views, windows)
        )
    intersection = local[0] & local[1]
    overlaps = tuple(window[span] for window, span in zip(windows, OVERLAP))
    bijection = induced_bijection(*overlaps)
    shared = intersection if bijection is not None else set()
    _, deterministic = index.query(windows)
    assert set(deterministic) <= shared <= intersection
    if brute and shared:
        sample = sorted(shared)[:5]
        if truth in shared and truth not in sample:
            sample.append(truth)
        for source in sample:
            audit_completion(source, windows, bijection)
    return {
        "left_count": len(local[0]), "right_count": len(local[1]),
        "independent_count": len(intersection), "shared_count": len(shared),
        "deterministic_count": len(deterministic),
        "original_retained": [truth in intersection, truth in shared, truth in deterministic],
        "free_example": sorted(shared - set(deterministic))[:2],
        "brute_checked": brute,
    }


def stats(cases):
    result = {}
    for name in ("left", "right", "independent", "shared", "deterministic"):
        counts = sorted(row[f"{name}_count"] for row in cases)
        result[name] = {
            "empty": counts.count(0),
            "singletons": counts.count(1),
            "count_min_median_max": [counts[0], counts[len(counts) // 2], counts[-1]],
        }
    return result


def edition(language, original, inputs):
    placements, alphabet = verse_menu(language, W012.CORPORA[language], inputs)
    index = Index(placements)
    assert len(placements) == original["verse_placements"]
    assert len(index.strings) == original["candidate_strings"]
    views = tuple(FreeView(index.strings, span) for span in WINDOWS)
    primary = defaultdict(list)
    for case in original["cases"]:
        truth = case["source"]["text"]
        for arm in ARMS:
            windows = case["arms"][arm]["glyphs"]
            result = evaluate(truth, windows, index, views, brute=case["case"] in (1, 13))
            primary[arm].append({"case": case["case"], "source": truth, **result})
    assert all(all(row["original_retained"]) for row in primary["copy"])

    strict = []
    for source in placements:
        text = source.text
        if source.rune < 26 or source.word != 0:
            continue
        left, right = index.richness[text]
        if left < 24 or right < 22:
            continue
        types = tagged(text)
        if any(a == b for a, b in zip(types[2:29], types[3:30])):
            continue
        strict.append((source, types))
    assert len(strict) == EXPECTED_STRICT[language]
    audit_indices = (0, len(strict) // 2, len(strict) - 1)
    seed = 993301 if language == "EN" else 993302
    charts = random.Random(seed)
    strict_cases = []
    for i, (source, types) in enumerate(strict):
        glyphs = []
        for span in WINDOWS:
            labels = chart(alphabet, charts)
            glyphs.append(tuple(labels[key] for key in types[span]))
        result = evaluate(source.text, glyphs, index, views, brute=i in audit_indices)
        assert all(result["original_retained"])
        strict_cases.append({"source": asdict(source), **result})
    summary = {arm: stats(rows) for arm, rows in primary.items()}
    gain = summary["copy"]["deterministic"]["singletons"] - summary["copy"]["shared"]["singletons"]
    return {
        "primary_summary": summary, "primary_cases": primary,
        "strict_summary": stats(strict_cases), "strict_cases": strict_cases,
        "strict_chart_seed": seed,
        "material_gain": 10 * gain >= len(primary["copy"]),
        "brute_queried": 2 * len(ARMS) + len(audit_indices),
    }


def main():
    utc = W012.utc()
    start = time.perf_counter()
    original = json.loads((RESULTS / "primary.json").read_text(encoding="utf-8"))
    inputs = {}
    tiny = audit_tiny()
    editions = {language: edition(language, case, inputs)
                for language, case in original["editions"].items()}
    assert inputs == original["inputs"]
    result = {"start": utc, "finish": W012.utc(), "seconds": time.perf_counter() - start,
              "inputs": inputs, "tiny_completed": tiny, "editions": editions}
    write_receipt("free_tags.json", result)
    for language, data in editions.items():
        print(language, data["material_gain"], data["primary_summary"]["copy"],
              data["strict_summary"], flush=True)


if __name__ == "__main__":
    main()
