"""Audit the finite Kalevala row-shape edit bounds with direct counts."""

import json
import os
import random
import signal
import subprocess
from collections import Counter, defaultdict
from itertools import permutations, zip_longest
from time import perf_counter

import copies
import source_checks
import trial

SEED = 2026120319805
BUDGETS = (2, 4, 8)
RECEIPT = trial.ROOT / "results/work/W198/repair_checks.json"
BINARY = trial.ROOT / "generated/work_W198/repair_bound"
NATIVE_SOURCE = trial.ROOT / "scripts/work/W198/repair_bound.cpp"
ASCII_RANKS = bytes(i + 33 if i < 83 else 0 for i in range(256))


def direct_site(glyphs, letters):
    glyph_frequency = sorted(Counter(glyphs).values(), reverse=True)
    letter_frequency = sorted(Counter(letters).values(), reverse=True)
    distance = sum(abs(a - b) for a, b in zip_longest(glyph_frequency, letter_frequency, fillvalue=0))
    assert distance % 2 == 0
    histogram = distance // 2
    by_glyph = {glyph: Counter(letter for g, letter in zip(glyphs, letters) if g == glyph) for glyph in set(glyphs)}
    by_letter = {letter: Counter(glyph for glyph, l in zip(glyphs, letters) if l == letter) for letter in set(letters)}
    split = len(glyphs) - sum(max(row.values()) for row in by_glyph.values())
    merge = len(glyphs) - sum(max(row.values()) for row in by_letter.values())
    return histogram, max(histogram, split, merge)


def direct_bound(sites, text, start):
    hist = bound = 0
    for site in sites:
        h, b = direct_site(site, text[start:start + len(site)])
        start += len(site)
        hist += h
        bound += b
    return hist, bound


def native(sites, chapters, requests):
    inputs = [f"{len(sites)} {len(chapters)}\n".encode("ascii")]
    inputs.extend(bytes(site).translate(ASCII_RANKS) + b"\n" for site in sites)
    for chapter, offsets in zip(chapters, requests):
        inputs.append(chapter.translate(ASCII_RANKS) + b"\n")
        inputs.append((" ".join(str(v) for v in [len(offsets)] + offsets) + "\n").encode("ascii"))
    result = subprocess.run([str(BINARY)], input=b"".join(inputs), stdout=subprocess.PIPE, timeout=120, check=True)
    return [list(map(int, row.split())) for row in result.stdout.splitlines()]


def qualification(rng):
    conservative = positive = 0
    for case in range(192):
        width = rng.randrange(3, 10)
        glyphs = tuple(rng.choices(range(6), k=width))
        truth = rng.sample(range(6), 6)
        source = [truth[glyph] for glyph in glyphs]
        edits = rng.randrange(min(width, 5))
        for index in rng.sample(range(width), edits):
            source[index] = (source[index] + 1 + rng.randrange(5)) % 6
        alphabet = list(dict.fromkeys(glyphs))
        exact = min(sum(chart[alphabet.index(glyph)] != letter for glyph, letter in zip(glyphs, source))
                    for chart in permutations(range(6), len(alphabet)))
        hist, bound = direct_site(glyphs, source)
        assert hist <= bound <= exact <= edits
        assert (bound == 0) == (exact == 0)
        conservative += bound < exact
        positive += edits == 0

        carrier = bytes([*rng.choices(range(6), k=10), *source, *rng.choices(range(6), k=12)])
        starts = len(carrier) - width + 1
        scores = [direct_site(glyphs, carrier[i:i + width]) for i in range(starts)]
        ([count, minimum, witness, histogram, _, *details],) = native([glyphs], [carrier], [list(range(starts))])
        assert count == len(scores) and histogram == min(h for h, _ in scores)
        assert minimum == scores[witness][1] == min(b for _, b in scores)
        assert details[:3] == [sum(b <= cutoff for _, b in scores) for cutoff in BUDGETS]
        assert details[3:] == [item for pair in scores for item in pair]
    assert conservative and positive
    return {"tiny": 192, "non_tight": conservative, "unedited": positive}


def row_sites(panels, mode):
    assignment = copies.cells_by_body(panels, mode)
    result = {}
    for name, cells in assignment.items():
        groups = defaultdict(list)
        for cell in cells:
            if cell is not None:
                groups[cell.site].append(cell.glyph)
        result[name] = tuple(groups.values())
    return result


def measure(sites, chapters, rng, c_denominator):
    width = sum(map(len, sites))
    eligible = [(i, chapter) for i, chapter in enumerate(chapters, 1) if len(chapter) >= width]
    requests = [[] for _ in eligible]
    requests[0].append(0)
    requests[-1].append(len(eligible[-1][1]) - width)
    for _ in range(22):
        run = rng.randrange(len(eligible))
        requests[run].append(rng.randrange(len(eligible[run][1]) - width + 1))
    result = {"windows": 0, "minimum": width + 1, "witness": None, "histogram_minimum": width + 1,
              "computed_refinements": 0, "survivors": [0, 0, 0], "direct_witness_checks": 0}
    rows = native(sites, [chapter for _, chapter in eligible], requests)
    assert len(rows) == len(eligible)
    for (runo, chapter), offsets, record in zip(eligible, requests, rows):
        count, minimum, witness, histogram, refined, b2, b4, b8, *audit = record
        assert count == len(chapter) - width + 1
        assert direct_bound(sites, chapter, witness)[1] == minimum
        assert audit == [value for start in offsets for value in direct_bound(sites, chapter, start)]
        result["direct_witness_checks"] += 1 + len(offsets)
        result["windows"] += count
        result["computed_refinements"] += refined
        result["histogram_minimum"] = min(result["histogram_minimum"], histogram)
        result["survivors"] = [a + b for a, b in zip(result["survivors"], (b2, b4, b8))]
        if minimum < result["minimum"]:
            result["minimum"], result["witness"] = minimum, [runo, witness]
    assert result["windows"] == c_denominator
    return result


def main():
    signal.alarm(600)
    started = perf_counter()
    subprocess.run(["clang++", "-std=c++17", "-O3", str(NATIVE_SOURCE), "-o", str(BINARY)],
                   check=True, env=dict(os.environ, TMPDIR=str(BINARY.parent) + "/"), timeout=60)
    rng = random.Random(SEED)
    controls = qualification(rng)
    source_result = json.loads(source_checks.RECEIPT.read_text(encoding="utf-8"))["results"]
    panels = trial.load_csv(trial.CSV.read_bytes())
    output = {}
    for language, file in source_checks.EDITION.items():
        chapters, _, _ = source_checks.get_source(language, (source_checks.SOURCE_DIR / file).read_bytes())
        for spaced in (False, True):
            label = f"{language}/{'spaced' if spaced else 'letters'}"
            reference = [source_checks.integers(source_checks.normalize(text, spaced)) for text in chapters]
            output[label] = {}
            for mode in trial.MODES:
                output[label][mode] = {
                    panel: measure(sites, reference, rng, source_result[label]["modes"][mode][panel]["windows"])
                    for panel, sites in row_sites(panels, mode).items()
                }
    receipt = {"seed": SEED, "controls": controls, "budgets": BUDGETS, "results": output,
               "seconds": perf_counter() - started}
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"controls": controls, "seconds": receipt["seconds"]}))


if __name__ == "__main__":
    main()
