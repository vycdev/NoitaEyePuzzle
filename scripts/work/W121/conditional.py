"""Replay the equal-swap null at the actual disclosed arrow sources."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

from inventory import allowed, as_fisher_yates, complete, shape_by_powers, tape_to_map
from replay import classify, edge_swaps, receive, unordered_components
from screen import (
    BOOKS, FINAL, ORDER, OUT, VERTICES, WINDOW, compose, decompose,
    edge_permutation, emit, obstruction_vertices, packet, read_runes, relative,
    rng, save, transposition,
)


DRAWS = 256


def independent_capacity(paths, cycles, inventory):
    support_cycles = set(cycles) - {"1"}
    result = set()
    for name, (length, fixed, moved) in inventory.items():
        if cycles["1"] > fixed or support_cycles - {str(length)}:
            continue
        if any(int(size) > length for size in paths):
            continue
        required = sum(paths.values()) + (cycles[str(length)] if length > 1 else 0)
        if required <= moved:
            result.add(name)
    return result


def score(arrows, inventory):
    graph = decompose(arrows)
    primary = {kind for kind, _ in obstruction_vertices(*graph)}
    _, paths, cycles, physical_flags = classify([(0, a, a, b) for a, b in arrows.items()])
    assert primary == physical_flags
    legal = complete(arrows, ORDER, inventory)[0]
    assert legal.keys() == independent_capacity(paths, cycles, inventory)
    return bool(primary), not legal


def replay_action(case, first, tape, positions, expected, standard_actions, shared):
    right = case["arms"]["single"]["source"]
    donor = right[FINAL]
    alternative = tape_to_map(tape)
    actions = {**standard_actions, donor: compose(shared, alternative)}
    outputs, frames = emit(right, case["key"], actions)
    decoded, physical_frames = receive(outputs, case["key"], donor, as_fisher_yates(alternative))
    assert decoded == right and frames[WINDOW] == tuple(physical_frames[WINDOW])
    assert all(physical_frames[WINDOW][site] == expected[glyph] for glyph, site in positions.items())
    assert all(expected[a] == b for a, b in zip(case["left_outputs"][WINDOW:], outputs[WINDOW:]))
    degrees = Counter(i for move in first + tape for i in move)
    lengths = [1] * (ORDER - len(degrees))
    for group in unordered_components(first + tape):
        size = len(group)
        edge_count = sum(degrees[i] for i in group) // 2
        if edge_count == size:
            assert size % 2 == 0
            lengths.extend([size // 2] * 2)
        else:
            assert edge_count == size - 1
            lengths.append(size)
    assert Counter(lengths) == Counter(map(len, decompose(dict(enumerate(expected)))[1]))


def replicate(row, sources, inventory):
    language, rune, quarter = row["language"], row["rune"], row["quarter"]
    verse = sources[language][rune]
    low, high = (i * len(verse) // 4 for i in (quarter, quarter + 1))
    cohort = f"inventory/{quarter}"
    case = packet(language, rune, verse[low:high], row["width"], cohort)
    assert case["offset"] + low == row["offset"]
    assert case["left_outputs"][WINDOW:] == row["disclosed_left"]
    _, left_frames = receive(case["left_outputs"], case["key"])
    left = left_frames[WINDOW]
    positions = {glyph: site for site, glyph in enumerate(left)}
    gauge = left[:]
    a, b = case["key"]["vertex_swaps"][case["left"][FINAL]]
    first = edge_swaps(a, b)
    for i, j in first:
        gauge[i], gauge[j] = gauge[j], gauge[i]
    shared = tape_to_map(case["key"]["shared_swap_tape"])
    actions = {
        letter: compose(shared, edge_permutation(VERTICES, transposition(VERTICES, pair), 5))
        for letter, pair in case["key"]["vertex_swaps"].items()
    }

    disclose = sorted(set(row["disclosed_left"]))
    moved = {left[site] for i, j in first for site in (i, j)}
    rng_action = rng(language, rune, "equal-swaps-conditional", cohort)
    rng_mask = rng(language, rune, "uniform-source-mask", cohort)
    totals = Counter()
    for trial in range(DRAWS):
        slots = rng_action.sample(range(ORDER), 22)
        tape = list(zip(slots[::2], slots[1::2]))
        right = gauge[:]
        for i, j in tape:
            right[i], right[j] = right[j], right[i]
        full = relative(left, right)
        uniform = rng_mask.sample(range(ORDER), len(disclose))
        for mode, sources in (("fixed", disclose), ("uniform", uniform)):
            primary, exact = score({i: full[i] for i in sources}, inventory)
            totals[f"{mode}_primary"] += primary
            totals[f"{mode}_exact"] += exact
        totals["legal_oracle"] += bool(shape_by_powers(full, inventory))
        if trial < 4:
            replay_action(case, first, tape, positions, full, actions, shared)
            totals["physical_replays"] += 1
    return {
        "language": language, "rune": rune, "quarter": quarter, "width": row["width"],
        "distinct": len(disclose), "on_first_matching": len(set(disclose) & moved),
        "both_on_first_matching": sum(left[i] in disclose and left[j] in disclose for i, j in first),
        "draws": DRAWS, "counts": totals,
    }


def main():
    started = perf_counter()
    raw = (OUT / "inventory.json").read_bytes()
    cases = json.loads(raw)["fresh_cases"]
    sources = {lang: read_runes(lang)[0] for lang in BOOKS}
    inventory = allowed(13, 5)
    results = [replicate(row, sources, inventory) for row in cases]
    totals = Counter()
    by_coverage = {}
    for row in results:
        totals.update(row["counts"])
        group = by_coverage.setdefault(row["distinct"], Counter())
        group.update(row["counts"])
        group["draws"] += row["draws"]
    summary = {
        "receipt_sha256": sha256(raw).hexdigest(),
        "script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "case_count": len(results), "draws": len(results) * DRAWS,
        "totals": totals, "by_coverage": by_coverage,
        "seconds_before_write": perf_counter() - started,
    }
    save("conditional.json", {**summary, "cases": results})
    print(json.dumps({key: value for key, value in summary.items() if key != "by_coverage"}, indent=2))


if __name__ == "__main__":
    main()
