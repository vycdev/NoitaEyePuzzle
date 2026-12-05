"""Short supplied registrations on native geometry and exact whole-menu references."""

import json
import random
import time
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations
from math import comb, factorial

from plants import fill
from replay import replay_graph, replay_panel
from screen import EAST, NAMES, PREFIX, RESULTS, Passage, build_components, run_menu, run_panel, write_result


WIDTH = 8
EAST_PANELS = tuple(p for p in NAMES if EAST[p] == 1)
WEST_PANELS = tuple(p for p in NAMES if EAST[p] == -1)


def layouts(length, cuts, width, spacing):
    steps = []
    for cut in cuts:
        for n_before in (3, 4):
            n_after = 7 - n_before
            stride = width + spacing
            if cut - PREFIX >= n_before * stride and length - cut >= n_after * stride:
                before = [cut - i * stride for i in range(n_before, 0, -1)]
                after = [cut + spacing + j * stride for j in range(n_after)]
                steps.append((cut, n_before, before + after))
    return steps


def source(rng, length, starts, repeat_counts, opening):
    fixed = list(opening) + [None] * (length - PREFIX)
    for start, n in zip(starts, repeat_counts):
        labels = rng.sample(range(83), WIDTH - n)
        fixed[start:start + WIDTH] = labels[:3] + labels[:n] + labels[3:]
    return fill(rng, fixed)


def make_case(index, lengths, cuts):
    rng = random.Random(34484000 + index)
    focal = (EAST_PANELS[index % len(EAST_PANELS)],
             WEST_PANELS[index % len(WEST_PANELS)])
    target = focal[index % 2]
    opening = fill(rng, [None] * PREFIX)
    charts = {p: rng.sample(range(83), 83) for p in NAMES}
    east = [p for p in NAMES if p not in focal and EAST[p] == 1]
    west = [p for p in NAMES if p not in focal and EAST[p] == -1]
    assert len(east) == 4 and len(west) == 3
    plans = {}
    for panel in focal:
        cut, before, starts = rng.choice(layouts(lengths[panel], cuts[panel], WIDTH, 1))
        inverse = {value: label for label, value in enumerate(charts[panel])}
        latent_opening = [inverse[value] for value in opening]
        repeats = [rng.choice((2, 3)) for _ in starts]
        tape_a = source(rng, lengths[panel], starts, repeats, latent_opening)
        tape_b = source(rng, lengths[panel], starts, repeats, latent_opening)
        if tape_a[cut - 1] == tape_b[cut]:
            banned = {tape_a[cut - 2], tape_a[cut], tape_b[cut]}
            tape_a[cut - 1] = rng.choice([glyph for glyph in range(83) if glyph not in banned])
        before_donors, after_donors = (east, west) if before == 4 else (west, east)
        sorted_donors = rng.sample(before_donors, len(before_donors)) + rng.sample(
            after_donors, len(after_donors))
        stationary_donors = rng.sample(east + west, 7)
        plans[panel] = (cut, starts, tape_a, tape_a[:cut] + tape_b[cut:],
                        sorted_donors, stationary_donors)

    def assemble(under_switch):
        tapes = {p: list(opening) + [None] * (lengths[p] - PREFIX) for p in NAMES}
        passages = []
        aliases = []
        for slot, panel in enumerate(focal):
            _, starts, continuous, joined, ordered, stationary = plans[panel]
            use_switch = under_switch and panel == target
            latent, donors = (joined, ordered) if use_switch else (continuous, stationary)
            tapes[panel] = [charts[panel][label] for label in latent]
            donor_start = 25 + slot * 10
            for i, (start, donor) in enumerate(zip(starts, donors)):
                tapes[donor][donor_start:donor_start + WIDTH] = [
                    charts[donor][label] for label in latent[start:start + WIDTH]]
                row = f"M{slot}{i}"
                passages.append(Passage(row, panel, start, donor, donor_start, WIDTH))
                aliases.append(Passage(row + "a", panel, start, donor, donor_start, 6))
        tapes = {p: fill(rng, pins) for p, pins in tapes.items()}
        return tapes, passages, aliases

    return focal, target, plans[target][0], assemble(True), assemble(False)


def label_table(groups, replayed, cuts, panel):
    east_count = 4 if panel in EAST_PANELS else 5
    table = {}
    for east in combinations((p for p in NAMES if p != panel), east_count):
        assignment = {p: 1 if p in east else -1 for p in NAMES if p != panel}
        score, boundary, trace = run_panel(groups, cuts, assignment)
        assert replay_panel(replayed, cuts, assignment) == (
            score, boundary, trace["training_cut"], trace["why"])
        table[frozenset(east)] = score
    return table


def rank_orders():
    for top in combinations(NAMES, 4):
        rest = [p for p in NAMES if p not in top]
        for next_two in permutations(rest, 2):
            yield top + next_two


def reference(tables, rankings):
    counts = Counter()
    panels = list(tables)
    for ranking in rankings:
        scores = []
        for panel in panels:
            count = 4 if panel in EAST_PANELS else 5
            filtered = [p for p in ranking[:6] if p != panel]
            scores.append(tables[panel][frozenset(filtered[:count])])
        counts[max(scores)] += 1
    return counts


def grade(packet, cuts, focal, audit_named=False):
    tapes, original, aliases = packet
    base, arrows = build_components(tapes, original)
    augmented, extra = build_components(tapes, original + aliases)
    assert all(len(base[p]) == len(augmented[p]) == (7 if p in focal else 2) for p in NAMES)
    for p in NAMES:
        assert [(c.start, c.end, c.donors, c.strength) for c in base[p]] == [
            (c.start, c.end, c.donors, c.strength) for c in augmented[p]]
    for row in original:
        assert arrows[row.name] == extra[row.name + "a"]
    score, selected, cut, _ = run_menu(augmented, cuts)
    assert run_menu(base, cuts)[:3] == (score, selected, cut)
    replayed, _, _ = replay_graph(tapes, original + aliases)
    tables = {p: label_table(augmented[p], replayed[p], cuts[p], p) for p in focal}
    counts = reference(tables, rank_orders())
    assert sum(counts.values()) * factorial(4) * factorial(3) == factorial(9)
    if audit_named:
        assert reference(tables, permutations(NAMES)) == {
            s: v * factorial(4) * factorial(3) for s, v in counts.items()}
    tail = Fraction(sum(n for s, n in counts.items() if s >= score), sum(counts.values()))
    return {"selected": selected, "cut": cut, "score": str(score), "tail": str(tail),
            "call": selected is not None and tail <= Fraction(1, 20),
            "null_histogram": {str(s): counts[s] for s in sorted(counts)}}


def resolution():
    counts = {}
    for e in (4, 5):
        for sizes in ((3, 3), (4, 3)):
            u, v = sizes
            options = 8 - u - v
            blocks = (set(range(u)), set(range(u, u + v)))
            numerator = sum(comb(options, e - n) for n in sizes if 0 <= e - n <= options)
            # Here a pure vote block fixes the side of every one of its donors.
            actual = 0
            for mask in combinations(range(8), e):
                east = set(mask)
                x, y = blocks
                actual += (x <= east and not y & east) or (y <= east and not x & east)
            assert actual == numerator
            counts[f"{e}_east_donors_{u}_{v}_components"] = str(Fraction(numerator, comb(8, e)))
    p = Fraction(4, 70)
    counts["simulation_at_most_19_of_399_given_4_of_70"] = float(sum(
        comb(399, i) * p ** i * (1 - p) ** (399 - i) for i in range(20)))
    return counts


def main():
    begin = time.perf_counter()
    geometry = json.loads((RESULTS / "geometry.json").read_text())["panels"]
    lengths = {p: geometry[p]["body_length"] for p in NAMES}
    cuts = {p: [row["cut"] for row in geometry[p]["native"]] for p in NAMES}
    widths = {p: max(w for w in range(1, lengths[p]) if layouts(lengths[p], cuts[p], w, 0))
              for p in NAMES}
    receipts = []
    for index in range(24):
        focal, target, truth, pos, neg = make_case(index, lengths, cuts)
        assert pos[0][target][:PREFIX] == neg[0][target][:PREFIX]
        assert [(r.name, r.left, r.start, r.other, r.length) for r in pos[1]] == [
            (r.name, r.left, r.start, r.other, r.length) for r in neg[1]]
        assert Counter((r.right, r.other, r.length) for r in pos[1]) == Counter(
            (r.right, r.other, r.length) for r in neg[1])
        true = grade(pos, cuts, focal, audit_named=index == 0)
        control = grade(neg, cuts, focal, audit_named=index == 0)
        got = (true["call"] and true["selected"] == target
               and abs(cuts[target].index(true["cut"]) - cuts[target].index(truth)) <= 1)
        receipts.append({"index": index, "target": target, "foci": focal, "truth": truth,
                         "positive": true, "stationary": control, "correct": got})
    correct = sum(row["correct"] for row in receipts)
    false = sum(row["stationary"]["call"] for row in receipts)
    print("full-menu short-window qualification:", correct, "/ 24 positive,", false, "/ 24 no switch")
    write_result("short_windows", {
        "width": WIDTH, "exact_resolution": resolution(), "best_4_3_width": widths,
        "fresh_correct": correct, "fresh_false": false,
        "tested_rank_blocks_per_packet": 2520, "checked_named_rankings": 2 * factorial(9),
        "cases": receipts,
    }, begin)


if __name__ == "__main__":
    main()
