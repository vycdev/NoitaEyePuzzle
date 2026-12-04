"""Frozen W318 crib, supplied-chart controls, and local tail shuffles."""
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from itertools import product
import json
from pathlib import Path
import random
import subprocess
from time import perf_counter

from scripts.work.W134.framing import ORDER, eye_bodies, load_text, passages

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W318"
SOURCE = "data/reference_texts/kalevala_finnish_pg7000.txt"
HEADS = (
    tuple("mi si nun ma nal le saat toi".split()),
    tuple("se mi nun ma nal le saat toi".split()),
)
TAIL = tuple("työn ti tuo ne lan jo ke hen".split())
TOKENS = tuple(dict.fromkeys((*HEADS[0], *HEADS[1], *TAIL)))
LAWS = ("raw", "minus_index")
RANKS = tuple(range(83))
PLANT_SEED = 3182253
NULL_SEED = 31820261204
DRAWS = 399


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


@dataclass(frozen=True)
class Setting:
    passage: str
    legs: tuple
    displacement: int
    assignment: int
    law: str

    def sources(self):
        return HEADS[self.assignment] + TAIL, HEADS[1 - self.assignment] + TAIL


def menu(atlas):
    assert all(row.width >= 20 for row in atlas)
    return tuple(
        Setting(row.identifier, tuple((body, start + shift) for body, start in row.legs),
                shift, order, law)
        for row, shift, order, law in product(atlas, (0, 4), (0, 1), LAWS)
    )


def extract(bodies, settings, width=16):
    starts = sorted({leg for setting in settings for leg in setting.legs})
    windows = {(panel, start): bodies[panel][start:start + width] for panel, start in starts}
    assert all(len(window) == width for window in windows.values())
    return windows


def source_check(hashes):
    lines = load_text(SOURCE, hashes).splitlines()
    originals = [lines[i - 1].strip() for i in (6433, 6434, 6439, 6440)]
    assert originals == [
        "mi sinun Manalle saattoi,", 'työnti Tuonelan jokehen?"',
        "se minun Manalle saattoi,", "työnti Tuonelan jokehen.",
    ]
    assert lines[5859].strip() == "Viidestoista runo"
    assert lines[6515].strip() == "Kuudestoista runo"
    word_widths = ((1, 2, 3, 2), (2, 3, 3), (1, 2, 3, 2), (2, 3, 3))
    for line, syllables, widths in zip(originals, (HEADS[0], TAIL, HEADS[1], TAIL), word_widths):
        words = []
        start = 0
        for width in widths:
            words.append("".join(syllables[start:start + width]))
            start += width
        assert start == 8
        assert words == line.rstrip(',.?"').lower().split()
    assert len(TOKENS) == 17 and set(TAIL).isdisjoint(HEADS[0] + HEADS[1])
    return originals


def observations(setting, windows):
    source = setting.sources()
    return tuple(
        tuple((leg, offset, token, glyph,
               (glyph - start - offset) % 83 if setting.law == "minus_index" else glyph)
              for offset, (token, glyph) in enumerate(zip(source[leg], windows[panel, start])))
        for leg, (panel, start) in enumerate(setting.legs)
    )


def bind(cell, forward, inverse):
    leg, offset, token, _, value = cell
    if token in forward and forward[token][4] != value:
        anchor = forward[token]
        return "forward", (anchor[0], anchor[1]), (leg, offset)
    if value in inverse and inverse[value][2] != token:
        anchor = inverse[value]
        return "inverse", (anchor[0], anchor[1]), (leg, offset)
    forward.setdefault(token, cell)
    inverse.setdefault(value, cell)
    return None


def first_conflict(cells, forward, inverse):
    for cell in cells:
        conflict = bind(cell, forward, inverse)
        if conflict is not None:
            return conflict
    return None


def forecasts(cells, forward):
    return tuple(
        (cell[0], cell[1], cell[2], forward[cell[2]][4], cell[4])
        for cell in cells if cell[2] in forward
    )


def grade(setting, windows):
    first, second = observations(setting, windows)
    forward, inverse = {}, {}
    conflict = first_conflict(first[:8] + second[:8], forward, inverse)
    if conflict:
        return "head", conflict, ()
    assert not forecasts(first[8:] + second[8:], forward)
    conflict = first_conflict(first[8:12], forward, inverse)
    if conflict:
        return "supply", conflict, ()
    predictions = forecasts(second[8:], forward)
    assert len(predictions) == 4
    conflict = first_conflict(second[8:] + first[12:], forward, inverse)
    if conflict:
        return "destination", conflict, predictions
    assert all(predicted == observed for _, _, _, predicted, observed in predictions)
    assert all(forward[cell[2]][4] == cell[4] for cell in first + second)
    return "exact", None, predictions


def matched_pairs(edges):
    """Maximum matching cardinality on the nine body names."""
    neighbors = {body: set() for body in ORDER}
    for left, right in edges:
        neighbors[left].add(right)
        neighbors[right].add(left)

    @lru_cache(None)
    def solve(remaining):
        if not remaining:
            return 0
        first, *rest = sorted(remaining)
        candidates = [solve(frozenset(rest))]
        for neighbor in neighbors[first] & remaining:
            candidates.append(1 + solve(frozenset(rest) - {neighbor}))
        return max(candidates)

    return solve(frozenset(ORDER))


def summarize(settings, grades):
    passing = [setting for setting, (stage, _, _) in zip(settings, grades) if stage == "exact"]
    pairs = {tuple(sorted(body for body, _ in setting.legs)) for setting in passing}
    return {
        "stages": dict(Counter(stage for stage, _, _ in grades)),
        "head_only_passes": 0,
        "forecast_cells": sum(len(predictions) for _, _, predictions in grades),
        "correct_forecasts": sum(
            expected == seen for _, _, predictions in grades for _, _, _, expected, seen in predictions
        ),
        "body_pairs": sorted(pairs),
        "matching_size": matched_pairs(pairs),
    }


def emit(chart, source, start, law):
    return tuple((chart[token] + start + offset) % 83 if law == "minus_index" else chart[token]
                 for offset, token in enumerate(source))


def sample_chart(rng, legs):
    while True:
        chart = dict(zip(TOKENS, rng.sample(RANKS, len(TOKENS))))
        emissions = [emit(chart, *leg) for leg in legs]
        if all(a != b for glyphs in emissions for a, b in zip(glyphs, glyphs[1:])):
            return chart, emissions


def synthetic(rng, setting, kind, mismatch_offset):
    sources = setting.sources()
    legs = [(source, start, setting.law) for (_, start), source in zip(setting.legs, sources)]
    first_chart, emissions = sample_chart(rng, legs[:1] if kind == "independent" else legs)
    if kind == "independent":
        second_chart, (second_emission,) = sample_chart(rng, legs[1:])
        emissions.append(second_emission)
    else:
        second_chart = first_chart.copy()

    if kind == "mismatch":
        token = TAIL[mismatch_offset]
        offset = 8 + mismatch_offset
        _, start = setting.legs[1]
        candidates = []
        for glyph in sorted(set(RANKS) - set(first_chart.values())):
            chart = dict(first_chart, **{token: glyph})
            changed = emit(chart, sources[1], start, setting.law)
            if all(a != b for a, b in zip(changed, changed[1:])):
                assert [i for i in range(16) if changed[i] != emissions[1][i]] == [offset]
                candidates.append((chart, changed))
        second_chart, emissions[1] = rng.choice(candidates)

    carrier = {panel: [None] * 130 for panel in ORDER}
    for (panel, start), emitted in zip(setting.legs, emissions):
        carrier[panel][start:start + 16] = emitted
    for body in carrier.values():
        for i, glyph in enumerate(body):
            if glyph is None:
                forbidden = {body[i - 1] if i else None, body[i + 1] if i + 1 < len(body) else None}
                body[i] = rng.choice([glyph for glyph in RANKS if glyph not in forbidden])
        assert all(a != b for a, b in zip(body, body[1:]))
    return carrier, (first_chart, second_chart)


def compare_all(settings, windows, oracle):
    grades = tuple(grade(setting, windows) for setting in settings)
    for setting, result in zip(settings, grades):
        assert oracle.grade(setting, windows) == result, setting
    summary = summarize(settings, grades)
    assert oracle.matching(summary["body_pairs"]) == summary["matching_size"]
    return grades, summary


def controls(settings, oracle):
    rng = random.Random(PLANT_SEED)
    records = []
    mismatch_offsets = (0, 4, 1, 5, 2, 6, 3, 7, 0, 4, 1, 5)
    for kind, count in (("positive", 24), ("mismatch", 12), ("independent", 12)):
        for i in range(count):
            serial = len(records)
            j = (serial % 18) * 8 + serial % 8
            setting = settings[j]
            target = mismatch_offsets[i] if kind == "mismatch" else None
            bodies, charts = synthetic(rng, setting, kind, target)
            windows = extract(bodies, settings)
            oracle.verify_plant(setting, windows, charts, target)
            grades, summary = compare_all(settings, windows, oracle)
            records.append({
                "kind": kind, "nominated_setting": j, "nominated_grade": grades[j],
                "altered_tail_offset": target, "passed_settings": [
                    k for k, item in enumerate(grades) if item[0] == "exact"
                ], "summary": summary,
            })
    positives = sum(r["nominated_grade"][0] == "exact" for r in records if r["kind"] == "positive")
    false_positives = sum(bool(r["passed_settings"]) for r in records if r["kind"] != "positive")
    qualified = positives >= 18 and false_positives <= 2
    return records, positives, false_positives, qualified


def shuffled_windows(rng, observed):
    shuffled = {}
    for key, window in observed.items():
        tail = list(window[8:])
        rng.shuffle(tail)
        shuffled[key] = window[:8] + tuple(tail)
    return shuffled


def write_receipt(filename, payload):
    raw = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    assert len(raw.encode("utf-8")) < 1024 ** 2
    (RESULTS / filename).write_text(raw, encoding="utf-8")


def main():
    from scripts.work.W318 import replay

    started = utc()
    begin = perf_counter()
    hashes = {}
    originals = source_check(hashes)
    atlas = passages(hashes)
    settings = menu(atlas)
    assert len(settings) == len(set(settings)) == 144
    assert replay.atlas_legs() == [row.legs for row in atlas]
    records, positives, false_positives, qualified = controls(settings, replay)
    write_receipt("primary_controls.json", {
        "start": started, "end": utc(), "seed": PLANT_SEED, "positive_nominated": positives,
        "negative_anywhere": false_positives, "qualified": qualified, "packets": records,
    })
    if not qualified:
        raise SystemExit("Synthetic qualification failed before target input.")

    bodies = eye_bodies(hashes)
    physical = replay.physical_bodies()
    assert bodies == {panel: tuple(cell[-1] for cell in cells) for panel, cells in physical.items()}
    observed = extract(bodies, settings)
    eye_grades, eye_summary = compare_all(settings, observed, replay)
    eye_rows = [
        replay.eye_record(setting, result, physical)
        for setting, result in zip(settings, eye_grades)
    ]
    rng = random.Random(NULL_SEED)
    null_summaries = []
    for _ in range(DRAWS):
        shuffled = shuffled_windows(rng, observed)
        replay.verify_shuffle(observed, shuffled)
        _, summary = compare_all(settings, shuffled, replay)
        null_summaries.append(summary)

    inclusive = 1 + sum(
        null["matching_size"] >= eye_summary["matching_size"] for null in null_summaries
    )
    write_receipt("primary.json", {
        "start": started, "end": utc(), "elapsed_seconds": perf_counter() - begin,
        "inputs_sha256": hashes, "source_lines": originals, "null_seed": NULL_SEED,
        "settings": len(settings), "distinct_windows": len(observed),
        "physical_body_trigrams_checked": sum(map(len, physical.values())),
        "eye_summary": eye_summary, "eye_rows": eye_rows, "nulls": null_summaries,
        "inclusive_upper_tail": [inclusive, DRAWS + 1],
        "lead": eye_summary["matching_size"] >= 2 and inclusive / (DRAWS + 1) <= .05,
    })
    print(json.dumps({"eye": eye_summary, "tail": [inclusive, DRAWS + 1],
                      "positive_nominated": positives, "negative_anywhere": false_positives}))


if __name__ == "__main__":
    main()
