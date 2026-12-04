"""Conservative rank-palette bound for arbitrary shared charts, with no key fit."""

import itertools
import json
import random
import time
from collections import Counter

from model import ALPHABET, MENU, MODULUS, OUT
from run import EulerSampler, NULLS, NULL_SEED, canonical_eyes, exact_order, verified_books

CONTROL_SEED = 20261204024631
PALETTES = {
    "EN": frozenset(range(26)) | {29},
    "FI": frozenset(range(30)),
    "FI_punctuation_digits": frozenset(range(30)) | {ALPHABET.index(c) for c in ".,!?'-:;()\"0123456789"},
}


def phase_masks(mod, count, sign, order, palette):
    remaining = set(range(1, mod))
    masks = set()
    factors = [pow(count, -sign * phase, mod) for phase in range(order)]
    while remaining:
        anchor = min(remaining)
        orbit = [anchor * factor % mod for factor in factors]
        assert len(set(orbit)) == order and set(orbit) <= remaining
        remaining.difference_update(orbit)
        occupied = [residue in palette for residue in orbit]
        doubled = occupied * 2
        masks.update(
            tuple(t for t, allowed in enumerate(doubled[shift:shift + order]) if allowed)
            for shift in range(order)
        )
    return sorted(masks)


def phase_histograms(bodies, order):
    histograms = {}
    for body in bodies:
        for i, glyph in enumerate(body):
            histograms.setdefault(glyph, [0] * order)[i % order] += 1
    return histograms


def deficits(histograms, masks):
    return {
        glyph: sum(row) - max(sum(row[t] for t in mask) for mask in masks)
        for glyph, row in histograms.items()
    }


def universal_bound(deficit):
    return sum(deficit.values()) - max(deficit.values(), default=0)


def replay_deficits(bodies, mod, count, sign, palette):
    by_glyph = {}
    for body in bodies:
        for i, glyph in enumerate(body):
            by_glyph.setdefault(glyph, []).append(pow(count, -sign * i, mod))
    return {
        glyph: min(
            sum((residue * factor) % mod not in palette for factor in factors)
            for residue in range(1, mod)
        )
        for glyph, factors in by_glyph.items()
    }


def tiny_oracle(rng):
    strict = 0
    tight = 0
    for mod in (5, 7):
        for _ in range(60):
            count = rng.randrange(2, mod)
            sign = rng.choice((1, -1))
            order = next(t for t in range(1, mod) if pow(count, t, mod) == 1)
            palette = {0} | {r for r in range(1, mod) if rng.getrandbits(1)}
            bodies = [bytes(rng.randrange(mod) for _ in range(12)), bytes(rng.randrange(mod) for _ in range(8))]
            masks = phase_masks(mod, count, sign, order, palette)
            deficit = deficits(phase_histograms(bodies, order), masks)
            assert deficit == replay_deficits(bodies, mod, count, sign, palette)
            bound = universal_bound(deficit)
            factor_rows = [[pow(count, -sign * t, mod) for t in range(len(body))] for body in bodies]
            optimum = min(
                sum(
                    field[glyph] * factor % mod not in palette
                    for body, factors in zip(bodies, factor_rows)
                    for glyph, factor in zip(body, factors)
                )
                for field in itertools.permutations(range(mod))
            )
            assert bound <= optimum
            tight += bound == optimum
            strict += bound < optimum
    return {"tight": tight, "strict": strict}


def control_packets(rng, receipt, books):
    for (clock, *_), plant in zip(MENU, receipt["plants"]):
        assert clock.label == plant["key"]
        palette = PALETTES[plant["language"]]
        chart = list(range(MODULUS))
        rng.shuffle(chart)
        packet = []
        for rune, start, end in plant["windows"]:
            plaintext = books[plant["language"]][rune][start:end]
            assert set(plaintext) <= palette
            packet.append(bytes(
                chart[clock.lookup[(factor * rank + clock.count) % MODULUS]]
                for rank, factor in zip(plaintext, clock.powers(len(plaintext)))
            ))
        order = exact_order(clock.count)
        masks = phase_masks(MODULUS, clock.count, clock.sign, order, palette)
        deficit = deficits(phase_histograms(packet, order), masks)
        assert not universal_bound(deficit)
        assert deficit == replay_deficits(packet, MODULUS, clock.count, clock.sign, palette)


def main():
    start = time.perf_counter()
    rng = random.Random(CONTROL_SEED)
    tiny = tiny_oracle(rng)
    receipt = json.loads((OUT / "main.json").read_bytes())
    books, _ = verified_books()
    control_packets(rng, receipt, books)
    eyes, chart, _ = canonical_eyes()
    samplers = [EulerSampler(body) for body in eyes]
    null_rng = random.Random(NULL_SEED)
    packets = [[bytes(sampler.draw(null_rng)) for sampler in samplers] for _ in range(NULLS)]
    from hashlib import sha256
    assert [sha256(b"".join(rows)).hexdigest() for rows in packets] == [
        item["sha256"] for item in receipt["eye_run"]["null_packets"]
    ]

    results = []
    for clock, rotation, *_ in MENU:
        if rotation:
            continue
        order = exact_order(clock.count)
        eye_hist = phase_histograms(eyes, order)
        independent = [phase_histograms([body], order) for body in eyes]
        null_hists = [phase_histograms(packet, order) for packet in packets]
        for name, palette in PALETTES.items():
            masks = phase_masks(MODULUS, clock.count, clock.sign, order, palette)
            assert 0 in palette and max(map(len, masks)) < order
            poison = [bytes((phase + lane) % 2 for phase in range(order)) for lane in (0, 1)]
            negative = deficits(phase_histograms(poison, order), masks)
            assert len(negative) == 2 and universal_bound(negative) > 0
            values = deficits(eye_hist, masks)
            assert values == replay_deficits(eyes, MODULUS, clock.count, clock.sign, palette)
            per_body = [universal_bound(deficits(hist, masks)) for hist in independent]
            assert per_body == [
                universal_bound(replay_deficits([body], MODULUS, clock.count, clock.sign, palette))
                for body in eyes
            ]
            nulls = [universal_bound(deficits(hist, masks)) for hist in null_hists]
            results.append({
                "setting": clock.label, "palette": name, "palette_size": len(palette),
                "different_phase_masks": len(masks), "deficit_bound_shared": universal_bound(values),
                "deficit_bound_per_body": per_body,
                "glyph_deficit_histogram": dict(sorted(Counter(values.values()).items())),
                "max_deficit": max(values.values()),
                "forced_zero_glyphs": [chart[glyph] for glyph, miss in values.items() if miss == sum(eye_hist[glyph])],
                "null_deficits": nulls, "two_phase_spread_glyphs_deficit": universal_bound(negative),
            })
    value = {
        "tiny_oracle": tiny, "known_text_renamed_packets": len(MENU), "control_seed": CONTROL_SEED,
        "scenes": results, "runtime_seconds": time.perf_counter() - start,
    }
    destination = OUT / "palette_bound.json"
    destination.write_text(json.dumps(value, indent=2) + "\n")
    print(f"{destination.name}  {value['runtime_seconds']:.3f}s")


if __name__ == "__main__":
    main()
