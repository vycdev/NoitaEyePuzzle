"""Find the minimum common repertoire expansion without selecting offsets or text."""

import json
import random
from pathlib import Path
from time import perf_counter, process_time

from . import repertoire, replay, row_resets, run


SEED = 377017


def upward_closure(requirements, size):
    support = bytearray(1 << size)
    for requirement in requirements:
        support[requirement] = 1
    for bit in (1 << i for i in range(size)):
        for start in range(0, len(support), 2 * bit):
            for mask in range(start, start + bit):
                if support[mask]:
                    support[mask + bit] = 1
    return support


def census(requirements, extra):
    size = len(extra)
    requirements = [set(items) for items in requirements]
    required = [items for items in requirements if 0 not in items]
    histogram = [0] * (size + 1)
    if not required:
        required = [{0}]
    closures = [upward_closure(items, size) for items in required]
    for mask, group in enumerate(zip(*closures)):
        if all(group):
            histogram[bin(mask).count("1")] += 1

    def as_set(mask):
        return {character for i, character in enumerate(extra) if mask & (1 << i)}

    def reduced_set(items):
        sorted_items = sorted((as_set(mask) for mask in items), key=len)
        minimal = []
        for option in sorted_items:
            if not any(smaller <= option for smaller in minimal):
                minimal.append(option)
        return minimal

    reference = [0] * (size + 1)
    direct = sorted((reduced_set(items) for items in required), key=len)
    for mask in range(1 << size):
        extended = as_set(mask)
        if all(any(option <= extended for option in unit) for unit in direct):
            reference[len(extended)] += 1
    assert reference == histogram
    assert sum(histogram)
    minimum = next(i for i, count in enumerate(histogram) if count)
    return {"minimum_extra": minimum, "compatible_extensions_at_minimum": histogram[minimum],
            "extensions_by_extra_count": histogram, "menu": 1 << size}


def requirement_options(ranks, alphabet, extra):
    extra_bit = {c: 1 << i for i, c in enumerate(extra)}
    assert len(extra) < 26
    stationary = {rank for rank in ranks if rank >= 26}
    requirements = []
    for d in range(len(alphabet)):
        symbols = {alphabet[(rank - d) % len(alphabet)] for rank in stationary}
        requirements.append(sum(extra_bit.get(c, 0) for c in symbols))
    return requirements


def controls(extra, source):
    rng = random.Random(SEED)
    little = "ABCDE"
    for _ in range(64):
        units = [rng.sample(range(1 << len(little)), 3) for _ in range(4)]
        result = census(units, little)
        assert result["menu"] == 32

    heldout = {language: run.halves(language)[1] for language in ("EN", "FI")}
    alphabet = run.ALPHABET
    glyph_ranks = {glyph: rank for rank, glyph in enumerate(run.PLANT_CHART)}
    requirements = []
    for _, case, panel, _, text, frame in run.plant_cases(heldout):
        plain = "".join(c if c not in extra else " " for c in text)
        widths = run.plot_widths(len(text) + 1, case + panel)
        columns = [3 * (i // 2) + i % 2 for width in widths for i in range(width)]
        wire = replay.encode(plain, columns[1:], frame, 1, run.CANONICAL,
                             source[2], source[1], run.PLANT_CHART)
        ranks = [glyph_ranks[c] for c in wire[1:]]
        options = requirement_options(ranks, alphabet, extra)
        assert options[frame % run.MODULUS] == 0
        requirements.append(options)
    assert len(requirements) == 72
    assert census(requirements, extra)["minimum_extra"] == 0
    return {"seed": SEED, "tiny_menus": 64, "full_size_bilingual_bodies": len(requirements)}


def main():
    utc, t0, c0 = run.utc(), perf_counter(), process_time()
    extra = "".join(c for c in run.ALPHABET if c not in repertoire.PALETTES["expanded"])
    assert len(extra) == 17
    supplied = controls(extra, replay.source(run.SOURCE))
    geometry, chart = run.supplied_eye()
    bounds = {}
    for mode, clear in (("canonical", False), ("clear66", True)):
        grouped = [row_resets.csv_groups(panel, chart, clear) for panel in geometry.values()]
        scopes = {
            "constant_per_panel": [[r for group in panel for _, r in group] for panel in grouped],
            "constant_per_row_pair": [[r for _, r in group] for panel in grouped for group in panel],
        }
        bounds[mode] = {}
        for scope, units in scopes.items():
            options = [requirement_options(unit, run.ALPHABET, extra) for unit in units]
            bounds[mode][scope] = census(options, extra)
    result = {
        "start_utc": utc, "end_utc": run.utc(),
        "wall_seconds": perf_counter() - t0, "cpu_seconds": process_time() - c0,
        "code": run.pin(Path(__file__).resolve()), "excluded_repertoire_characters": len(extra),
        "supplied": supplied, "bounds": bounds,
    }
    run.write_json(run.RESULTS / "repertoire_extension.json", result)
    print(json.dumps({key: result[key] for key in ("start_utc", "end_utc", "wall_seconds", "bounds")}))


if __name__ == "__main__":
    main()
