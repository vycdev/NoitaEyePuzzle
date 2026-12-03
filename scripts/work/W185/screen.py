"""Frozen W185 selector, supplied-marker calibration and reversible Eye control."""

import argparse
import csv
import hashlib
import itertools
import json
import random
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W185"
BULK = ROOT / "generated/work_W185"
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
ENGINE_NAMES = tuple(("east" if name[0] == "E" else "west") + name[1] for name in NAMES)
MENU = tuple(itertools.product(range(1, 5), range(1, 4)))
TRAIN_PAIRS = tuple(itertools.combinations(range(6), 2))
TEST_PAIRS = tuple(itertools.product((0, 1, 3), (6, 7, 8)))
OPENING = 24
CHECK = range(27, 40)
DRAWS = 399
STEPS = 4096
ALPHABET = tuple(range(83))
SEEDS = (185001, 185002, 185003)


def as_json(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv():
    path = ROOT / "data/derived/trigrams.csv"
    rows = {name: [] for name in ENGINE_NAMES}
    with path.open(newline="", encoding="utf-8") as handle:
        for record in csv.DictReader(handle):
            row = rows[record["message"]]
            assert int(record["index"]) == len(row)
            digits = tuple(map(int, record["digits_base5"]))
            assert len(digits) == 3 and all(0 <= digit < 5 for digit in digits)
            value = int(record["value"])
            assert value == 25 * digits[0] + 5 * digits[1] + digits[2]
            row.append(value)
    raw = tuple(tuple(rows[name]) for name in ENGINE_NAMES)
    assert len({row[0] for row in raw}) == 9
    return tuple(row[1:] for row in raw)


def coordinates(slot):
    start, width = slot
    return tuple(index for index in range(OPENING + width) if not start <= index < start + width)


def pairs_by_fork(packet):
    forks = {}
    for pair in itertools.combinations(range(len(packet)), 2):
        a, b = pair
        forks[pair] = next(
            index for index, (left, right) in enumerate(zip(packet[a], packet[b])) if left != right
        )
    return forks


def fork_eligible(forks, pairs, slot):
    return tuple(pair for pair in pairs if forks[pair] < slot[0])


def reuse_edges(packet, pairs, slot):
    start, width = slot
    return tuple(
        (a, b) for a, b in pairs if packet[a][start:start + width] == packet[b][start:start + width]
    )


def matching_size(edges):
    for size in range(3, 0, -1):
        for matching in itertools.combinations(edges, size):
            if all(len({pair[axis] for pair in matching}) == size for axis in (0, 1)):
                return size
    return 0


def supported(left, right, sites):
    occurrences = defaultdict(list)
    by_source, by_target = defaultdict(set), defaultdict(set)
    for index in sites:
        a, b = left[index], right[index]
        occurrences[a, b].append(index)
        by_source[a].add(b)
        by_target[b].add(a)
    return {
        (a, b): indices for (a, b), indices in occurrences.items()
        if len(indices) >= 2 and len(by_source[a]) == len(by_target[b]) == 1
    }


def predict(packet, pairs, slot, detail):
    sites = coordinates(slot)
    hits = set()
    correct_cells, conflict_cells = 0, 0
    pair_rows = []
    for a, b in pairs:
        left, right = packet[a], packet[b]
        arrows = supported(left, right, sites)
        forward = {source: target for source, target in arrows}
        inverse = {target: source for source, target in arrows}
        events = []
        for index in CHECK:
            source, target = observed = (left[index], right[index])
            inferred_target, inferred_source = forward.get(source), inverse.get(target)
            if observed in arrows:
                hits.add(observed)
                correct_cells += 1
                if detail:
                    events.append((index, observed, "correct", (observed, arrows[observed]), None))
            elif inferred_target is not None or inferred_source is not None:
                conflict_cells += 1
                if detail:
                    direct = None
                    reverse = None
                    if inferred_target is not None:
                        key = source, inferred_target
                        direct = key, arrows[key]
                    if inferred_source is not None:
                        key = inferred_source, target
                        reverse = key, arrows[key]
                    events.append((index, observed, "conflict", direct, reverse))
        if detail:
            pair_rows.append({"pair": (a, b), "events": events, "supported": sorted(arrows.items())})
    result = {"slot": slot, "correct": len(hits), "correct_cells": correct_cells, "conflicts": conflict_cells}
    if detail:
        result.update({"pairs": pair_rows, "distinct_correct": sorted(hits), "training_sites": sites})
    return result


def selector(packet, detail=False):
    forks = pairs_by_fork(packet)
    base = {
        pair: len(supported(packet[pair[0]], packet[pair[1]], range(OPENING)))
        for pair in TRAIN_PAIRS
    }
    menu = []
    for slot in MENU:
        eligible = fork_eligible(forks, TRAIN_PAIRS, slot)
        repeats = reuse_edges(packet, eligible, slot)
        sites = coordinates(slot)
        gain = sum(len(supported(packet[a], packet[b], sites)) - base[a, b] for a, b in eligible)
        menu.append((slot, eligible, repeats, gain))
    slot, _, train_reuse_edges, gain = max(
        menu, key=lambda x: (len(x[2]), x[3], -x[0][1], -x[0][0])
    )
    pairs = fork_eligible(forks, TEST_PAIRS, slot)
    repeated = reuse_edges(packet, pairs, slot)
    size = matching_size(repeated)
    held = predict(packet, pairs, slot, detail)
    others = [predict(packet, pairs, candidate, detail) for candidate in ((0, 0), *MENU)
              if candidate != slot and candidate[1] in (0, slot[1])]
    margin = held["correct"] - max(other["correct"] for other in others)
    training_reuse = len(train_reuse_edges)
    call = training_reuse > 0 and size >= 2 and held["correct"] >= 3 and held["conflicts"] == 0 and margin > 0
    score = (int(call), min(training_reuse, size), margin, held["correct"],
             -held["conflicts"], training_reuse, size)
    result = {"slot": slot, "train_reuse": training_reuse, "train_gain": gain, "test_reuse": repeated,
              "matching": size, "eligible": pairs, "predictions": held, "alternatives": others,
              "margin": margin, "call": call, "score": score}
    if detail:
        result.update({"menu": menu, "forks": sorted(forks.items())})
    return result


def nondouble(sequence):
    return all(a != b for a, b in zip(sequence, sequence[1:]))


def draw_carrier(rng, length, prefix):
    sequence = list(prefix)
    while len(sequence) < length:
        previous = sequence[-1] if sequence else None
        sequence.append(rng.choice([role for role in range(13) if role != previous]))
    return sequence


def make_charts(rng, slot, planted):
    start, width = slot
    draw = rng.sample(ALPHABET, 26)
    left, right = draw[:13], draw[13:]
    if start > 1:
        right[12] = left[12]
    marker = tuple(left[2 * index] for index in range(width)) if planted else ()
    for index, value in enumerate(marker):
        right[2 * index + 1] = value
    assert len(set(left)) == len(set(right)) == 13
    return (left, right), marker


def place_support(rng, roles, positions, fixed):
    for _ in range(1000):
        placement = dict(zip(rng.sample(positions, len(roles)), roles))
        joined = fixed | placement
        if all(value != joined.get(index + 1) for index, value in joined.items()):
            return joined
    raise RuntimeError("could not draw a legal support block")


def supplied_indicator(rng, slot):
    start, width = slot
    charts, marker = make_charts(rng, slot, planted=True)
    fixed = {0: 11} if start == 1 else {0: 12, 1: 11}
    fixed.update({24: 0, 25: 1, 26: 0})
    fixed = place_support(rng, list(range(2 * width)) * 2, range(max(7, start + width + 1), 24), fixed)
    fixed = place_support(rng, list(range(2 * width)), CHECK, fixed)
    role_sequence = []
    for index in range(40):
        if start <= index < start + width:
            role_sequence.append(None)
            continue
        if index in fixed:
            role_sequence.append(fixed[index])
            continue
        forbidden = {role_sequence[-1], fixed.get(index + 1)}
        if index <= 6:
            forbidden.add(12)
        if index == start - 1:
            forbidden.update((0, 1))
        if index == start + width:
            forbidden.update((2 * width - 2, 2 * width - 1))
            forbidden.add(role_sequence[start - 1])
        role_sequence.append(rng.choice([role for role in range(13) if role not in forbidden]))
    packet = []
    for panel in range(9):
        chart = charts[int(panel >= 3)]
        extended = draw_carrier(rng, 64, role_sequence)
        sequence = tuple(marker[index - start] if role is None else chart[role]
                         for index, role in enumerate(extended))
        stripped = sequence[:start] + sequence[start + width:]
        exact = tuple(chart[role] for role in extended if role is not None)
        assert nondouble(sequence) and nondouble(exact) and stripped == exact
        packet.append(sequence)
    return tuple(packet)


def shared_opening(rng, slot):
    start, _ = slot
    charts, _ = make_charts(rng, slot, planted=False)
    initial = (11,) if start == 1 else (12, 11)
    prefixes = [draw_carrier(rng, size, initial) for size in (20, 16)]
    packet = []
    for panel in range(9):
        index = int(panel >= 3)
        sequence = tuple(charts[index][role] for role in draw_carrier(rng, 64, prefixes[index]))
        assert nondouble(sequence)
        packet.append(sequence)
    return tuple(packet)


def calibration():
    summary, packets = [], []
    for name, make, seed in (("indicator", supplied_indicator, SEEDS[0]), ("shared_opening", shared_opening, SEEDS[1])):
        rng = random.Random(seed)
        for slot in MENU:
            for repetition in range(2):
                packet = make(rng, slot)
                decision = selector(packet)
                summary.append({"arm": name, "stratum": slot, "replicate": repetition + 1,
                                "chosen": decision["slot"], "structure": decision["call"],
                                "success": decision["call"] and (name == "shared_opening" or decision["slot"] == slot),
                                "train_reuse": decision["train_reuse"], "train_gain": decision["train_gain"],
                                "heldout_matching": decision["matching"], "score": decision["score"]})
                packets.append(packet)
    as_json(BULK / "calibration_packets.json", packets)
    as_json(RESULTS / "calibration.json", summary)
    counts = Counter(row["arm"] for row in summary if row["success"])
    print("calibration", dict(counts), "out of 24 per arm", flush=True)


class OpeningNull:
    """Uniform-conditional hub-and-spoke sampler with a reversible one-step kernel."""

    def __init__(self, packet):
        self.depths = pairs_by_fork(packet)
        assert max(self.depths.values()) <= OPENING
        self.alphabet = tuple(sorted(set(itertools.chain.from_iterable(packet))))
        self.n_panels = len(packet)
        self.suffix_counts = [Counter(row[OPENING:]) for row in packet]
        self.opening_partition = [partition(row[:OPENING]) for row in packet]
        self.suffix_positions = [range(OPENING, len(row)) for row in packet]

        roots = list(range(self.n_panels * OPENING))

        def find(index):
            while roots[index] != index:
                index = roots[index]
            return index

        def join(a, b):
            roots[find(a)] = find(b)

        for panel, row in enumerate(packet):
            first = {}
            for site, value in enumerate(row[:OPENING]):
                index = self.index(panel, site)
                join(index, first.setdefault(value, index))
        for (a, b), depth in self.depths.items():
            for site in range(depth):
                join(self.index(a, site), self.index(b, site))

        self.components = defaultdict(list)
        self.nodes = {}
        for panel, row in enumerate(packet):
            for site, value in enumerate(row[:OPENING]):
                node = find(self.index(panel, site))
                self.components[node].append((panel, site))
                self.nodes[panel, site] = node
                assert packet[self.components[node][0][0]][self.components[node][0][1]] == value

        self.neighbors = defaultdict(set)
        for panel in range(self.n_panels):
            nodes = {self.nodes[panel, site] for site in range(OPENING)}
            for a, b in itertools.combinations(nodes, 2):
                self.forbid(a, b)
        self.suffix_forks = defaultdict(list)
        for (a, b), depth in self.depths.items():
            if depth == OPENING:
                self.suffix_forks[a].append(b)
                self.suffix_forks[b].append(a)
            else:
                self.forbid(self.nodes[a, depth], self.nodes[b, depth])
        self.options = tuple(self.components)
        self.boundaries = {
            node: tuple(panel for panel, site in cells if site == OPENING - 1)
            for node, cells in self.components.items()
        }
        self.representatives = {node: cells[0] for node, cells in self.components.items()}
        self.verify(packet)

    @staticmethod
    def index(panel, site):
        return panel * OPENING + site

    def forbid(self, a, b):
        assert a != b
        self.neighbors[a].add(b)
        self.neighbors[b].add(a)

    def verify(self, packet):
        assert self.depths == pairs_by_fork(packet)
        assert self.opening_partition == [partition(row[:OPENING]) for row in packet]
        assert self.suffix_counts == [Counter(row[OPENING:]) for row in packet]
        assert set(self.alphabet) == set(itertools.chain.from_iterable(packet))
        assert all(map(nondouble, packet))

    def advance(self, packet, rng, steps, fixed_suffix=False):
        rows = [list(row) for row in packet]
        colors = {node: rows[panel][site] for node, (panel, site) in self.representatives.items()}
        counts = Counter(itertools.chain.from_iterable(rows))
        updates = Counter()
        for _ in range(steps):
            if fixed_suffix or rng.getrandbits(1):
                node = rng.choice(self.options)
                old = colors[node]
                cells = self.components[node]
                blocked = {colors[neighbor] for neighbor in self.neighbors[node]}
                blocked.update(rows[panel][OPENING] for panel in self.boundaries[node])
                # If this is the last component carrying old, leaving old would
                # violate the exact alphabet constraint. The reverse sees the same law.
                if counts[old] == len(cells):
                    continue
                new = rng.choice([candidate for candidate in self.alphabet if candidate not in blocked])
                if new == old:
                    continue
                colors[node] = new
                for panel, site in cells:
                    rows[panel][site] = new
                counts[old] -= len(cells)
                counts[new] += len(cells)
                updates["recolor"] += 1
            else:
                panel = rng.randrange(self.n_panels)
                row = rows[panel]
                i, j = rng.sample(self.suffix_positions[panel], 2)
                if row[i] == row[j]:
                    continue
                row[i], row[j] = row[j], row[i]
                no_double = all(row[k] != row[k - 1] for k in (i, i + 1, j, j + 1) if k < len(row))
                no_fork_loss = OPENING not in (i, j) or all(
                    row[OPENING] != rows[other][OPENING] for other in self.suffix_forks[panel]
                )
                if no_double and no_fork_loss:
                    updates["swap"] += 1
                else:
                    row[i], row[j] = row[j], row[i]
        return tuple(map(tuple, rows)), dict(updates)


def partition(sequence):
    classes = {}
    return tuple(classes.setdefault(value, i) for i, value in enumerate(sequence))


def draw_null(packet, decision, fixed_suffix=False, seed=SEEDS[2]):
    started = time.monotonic()
    rng = random.Random(seed)
    law = OpeningNull(packet)
    hub, to_hub = law.advance(packet, rng, STEPS, fixed_suffix)
    law.verify(hub)
    variants, scores, identities = [], [], defaultdict(set)
    changed_slot_labels, changed_slot_equality = Counter(), Counter()
    cohort = tuple(dict.fromkeys((*TRAIN_PAIRS, *TEST_PAIRS)))
    original_tuples = {
        slot: tuple(reuse_edges(packet, fork_eligible(law.depths, cohort, slot), slot))
        for slot in MENU
    }
    updates = Counter()
    for _ in range(DRAWS):
        variant, changes = law.advance(hub, rng, STEPS, fixed_suffix)
        law.verify(variant)
        scores.append(selector(variant)["score"])
        variants.append(variant)
        updates.update(changes)
        for slot in MENU:
            start, width = slot
            pairs = fork_eligible(law.depths, cohort, slot)
            for a, b in pairs:
                if any(variant[panel][start:start + width] != packet[panel][start:start + width]
                       for panel in (a, b)):
                    changed_slot_labels[slot] += 1
            edges = reuse_edges(variant, pairs, slot)
            identities[slot].add(edges)
            if edges != original_tuples[slot]:
                changed_slot_equality[slot] += 1
    upper = sum(score >= decision["score"] for score in scores)
    stem = "fixed_suffix" if fixed_suffix else "null"
    packets_path = BULK / (stem + "_packets.json")
    packets_path.write_text(json.dumps(variants, separators=(",", ":")) + "\n", encoding="utf-8")
    summary = {
        "seed": seed, "draws": DRAWS, "steps_each": STEPS, "fixed_suffix": fixed_suffix,
        "components": len(law.options), "alphabet_size": len(law.alphabet),
        "updates_to_hub": to_hub, "updates_in_children": dict(updates),
        "tail_numerator": upper + 1, "tail_denominator": DRAWS + 1,
        "structural_calls": sum(score[0] for score in scores), "scores": scores,
        "tuple_variation": [{"slot": slot, "edge_patterns": len(identities[slot]),
                             "draws_with_changed_edges": changed_slot_equality[slot],
                             "eligible_pair_draws_with_changed_labels": changed_slot_labels[slot]}
                            for slot in MENU],
        "packets_sha256": sha256(packets_path), "packets_bytes": packets_path.stat().st_size,
        "elapsed_seconds": round(time.monotonic() - started, 3),
    }
    as_json(RESULTS / (stem + ".json"), summary)
    print(stem, "inclusive tail", upper + 1, "/", DRAWS + 1, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("calibration", "eyes", "resume-null", "fixed-suffix"))
    args = parser.parse_args()
    started = time.monotonic()
    if args.stage == "calibration":
        calibration()
    elif args.stage == "eyes":
        packet = read_csv()
        decision = selector(packet, detail=True)
        as_json(RESULTS / "eyes.json", decision)
        print("Eye selector", decision["slot"], "score", decision["score"], flush=True)
        draw_null(packet, decision)
    else:
        packet = read_csv()
        decision = json.loads((RESULTS / "eyes.json").read_text(encoding="utf-8"))
        decision["score"] = tuple(decision["score"])
        fixed_suffix = args.stage == "fixed-suffix"
        seed = 185004 if fixed_suffix else SEEDS[2]
        draw_null(packet, decision, fixed_suffix=fixed_suffix, seed=seed)
    print("elapsed seconds", round(time.monotonic() - started, 3), flush=True)


if __name__ == "__main__":
    main()
