#!/usr/bin/env python3
"""Test literal W281 continuations using the names learned for head glyphs."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import groupby, product
import json
import random
from time import perf_counter

import inputs
import replay
from restarts import trail
from screen import DECOY_SEED, Frame, N_SHUFFLES, SOURCE, SPACES, decoys, encoding, utc


TRAIL_SEED = 20261204285
PLANT_SEED = 281906
OUT = inputs.ROOT / "results/work/W281/homophones.json"


@dataclass(frozen=True)
class Fit:
    head_exact: bool
    pair_exact: bool
    forecast: int
    correct: int
    forecast_tags: int
    aliases: int
    replacements: int

    @property
    def qualifies(self):
        return self.pair_exact and self.forecast >= 6 and self.forecast_tags >= 3


def grade(tags, glyphs, cut):
    head, all_counts = {}, defaultdict(Counter)
    head_exact = True
    for i, (tag, glyph) in enumerate(zip(tags, glyphs)):
        if i < cut:
            head_exact &= head.setdefault(glyph, tag) == tag
        all_counts[glyph][tag] += 1
    distance = len(tags) - sum(max(v.values()) for v in all_counts.values())
    aliases = Counter(next(iter(counts)) for counts in all_counts.values()) if not distance else {}
    forecasts = [(head[glyph], tag) for tag, glyph in zip(tags[cut:], glyphs[cut:])
                 if glyph in head and tag[0] != " "] if head_exact else []
    return Fit(head_exact, distance == 0, len(forecasts), sum(a == b for a, b in forecasts),
               len({a for a, b in forecasts if a == b}), max(aliases.values(), default=0), distance)


def independent(tags, glyphs, cut):
    pairs = sorted((glyph, i) for i, glyph in enumerate(glyphs))
    head_exact, pair_exact = True, True
    nforecast, correct, hits, aliases, distance = 0, 0, set(), Counter(), 0
    for _, group in groupby(pairs, key=lambda x: x[0]):
        indices = [i for _, i in group]
        training = {tags[i] for i in indices if i < cut}
        whole = [tags[i] for i in indices]
        head_exact &= len(training) <= 1
        pure = len(set(whole)) == 1
        pair_exact &= pure
        if pure:
            aliases[whole[0]] += 1
        distance += len(whole) - max(whole.count(tag) for tag in whole)
        if len(training) == 1:
            trained = training.pop()
            for i in indices:
                if i >= cut and tags[i][0] != " ":
                    nforecast += 1
                    if trained == tags[i]:
                        correct += 1
                        hits.add(trained)
    if not head_exact:
        nforecast, correct, hits = 0, 0, set()
    return Fit(head_exact, pair_exact, nforecast, correct, len(hits),
               max(aliases.values(), default=0) if pair_exact else 0, distance)


def tiny_controls():
    cases = 0
    for size in range(1, 6):
        for tags, glyphs in product(product(("A", "B"), repeat=size), product((0, 1), repeat=size)):
            brute = min(sum(chart[g] != tag for tag, g in zip(tags, glyphs))
                        for chart in product(("A", "B"), repeat=2))
            fit = grade(tags, glyphs, size // 2)
            assert fit == independent(tags, glyphs, size // 2)
            assert fit.replacements == brute
            cases += 1
    return cases


def planted(forms):
    rng = random.Random(PLANT_SEED)
    cases = 0
    for spaces, gap, _ in product(SPACES, (0, 1), range(4)):
        tags, cut, tail = forms[spaces]
        ranks = rng.sample(range(83), len(set(tags)) + 2)
        chart = dict(zip(dict.fromkeys(tags), ranks))
        example = list(chart[tag] for tag in tags)
        head_only_alias, tail_only_alias = ranks[-2:]
        first = next(i for i, tag in enumerate(tags[:cut]) if tags[:cut].count(tag) > 1)
        second = next(i for i in range(cut, len(tags)) if tags[i] != tags[first])
        example[first], example[second] = head_only_alias, tail_only_alias
        carrier = example[:cut] + [82] * gap + example[cut:]
        frame = Frame("E1", spaces, 24, gap, cut, tail)
        shown = tuple(carrier[pos - frame.start] for pos in frame.positions())
        assert shown == tuple(example)
        fit = grade(tags, shown, cut)
        assert fit == independent(tags, shown, cut)
        assert fit.qualifies and fit.aliases == 2
        example[second] = head_only_alias
        broken = grade(tags, example, cut)
        assert broken == independent(tags, example, cut)
        assert broken.head_exact and not broken.pair_exact and broken.replacements == 1
        assert grade(tags[cut:], example[cut:], tail).head_exact
        cases += 1
    return cases


def forms_for(source):
    return {s: encoding(source, s, "tagged") for s in SPACES}


def scan(frames, bodies, forms):
    counts = Counter()
    aliases = Counter()
    minimum = None
    fits = []
    for frame in frames:
        body = bodies[frame.panel]
        glyphs = body[frame.start:frame.seam] + body[frame.tail_start:frame.tail_start + frame.tail_length]
        tags, cut, _ = forms[frame.spaces]
        fit = grade(tags, glyphs, cut)
        assert fit == independent(tags, glyphs, cut)
        counts["evaluated"] += 1
        counts["head_exact"] += fit.head_exact
        counts["pair_exact"] += fit.pair_exact
        counts["qualified"] += fit.qualifies
        if minimum is None or fit.replacements < minimum:
            minimum = fit.replacements
        if fit.pair_exact:
            aliases[fit.aliases] += 1
            fits.append({"frame": vars(frame), "fit": vars(fit)})
    return counts, minimum, aliases, fits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preflight", action="store_true", help="run only target-free sanity checks")
    args = parser.parse_args()
    started = utc()
    clock = perf_counter()
    forms = forms_for(SOURCE)
    tiny = tiny_controls()
    plants = planted(forms)
    if args.preflight:
        print(f"W281 homophone preflight passed {tiny} tiny checks and {plants} planted cases", utc())
        return
    receipts, messages, atlas, physical = inputs.load()
    _, checked, _ = replay.coordinates(messages, atlas)
    assert physical == checked
    bodies = {p: tuple(cell["value"] for cell in cells) for p, cells in checked.items()}
    frames = [Frame(p, spaces, start, gap, cut, tail)
              for p, body in bodies.items()
              for spaces, (_, cut, tail) in forms.items()
              for gap in (0, 1)
              for start in range(inputs.MASK, len(body) - cut - tail - gap + 1)]
    eye_counts, minimum, aliases, fits = scan(frames, bodies, forms)
    for witness in fits:
        frame = Frame(**witness["frame"])
        tags = forms[frame.spaces][0]
        glyphs = [checked[frame.panel][p]["value"] for p in frame.positions()]
        for tag, glyph in zip(tags, glyphs):
            assert tags[glyphs.index(glyph)] == tag

    source_controls = []
    for source, _ in decoys(random.Random(DECOY_SEED)):
        count, distance, _, _ = scan(frames, bodies, forms_for(source))
        source_controls.append({"counts": count, "minimum_replacements": distance})
    trail_controls = []
    rng = random.Random(TRAIL_SEED)
    for _ in range(N_SHUFFLES):
        counts, distance, _, _ = scan(frames, {p: trail(body, rng) for p, body in bodies.items()}, forms)
        trail_controls.append({"counts": counts, "minimum_replacements": distance})
    tails = {label: (1 + sum(r["counts"]["qualified"] >= eye_counts["qualified"] for r in results))
             / (len(results) + 1)
             for label, results in (("source", source_controls), ("trail", trail_controls))}
    report = {
        "started_utc": started, "ended_utc": utc(), "wall_seconds": perf_counter() - clock,
        "inputs": receipts, "tiny_checks": tiny, "plants": plants, "plant_seed": PLANT_SEED,
        "eye_counts": eye_counts, "minimum_replacements": minimum,
        "exact_alias_counts": aliases, "eye_matches": fits,
        "source_null": source_controls, "source_seed": DECOY_SEED,
        "trail_null": trail_controls, "trail_seed": TRAIL_SEED, "tails": tails,
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("tiny_checks", "plants", "eye_counts",
                                                   "minimum_replacements", "tails", "wall_seconds")}, indent=2))


if __name__ == "__main__":
    main()
