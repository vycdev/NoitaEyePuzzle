"""Fixed-advance W388 homophones with exact rank-link and positional nulls."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import permutations, product
import json
from random import Random
from time import perf_counter

from advances import rotations
from replay import evidence, geometry, glyph_windows, load_physical, reconstitute
from run import revalue
from screen import ARMS, GLYPHS, MAXIM, RANK, RESULTS, WIDTHS
from screen import branch_labels, freeze_digest, load_csv, placements


SIZE = len(GLYPHS)
SHUFFLE_SEED = 2026120538808
CONTROL_SEED = 2026120538809
SHUFFLES = 999


@dataclass(frozen=True)
class Corrected:
    key: tuple
    step: int
    values: tuple
    ties: tuple


def tied_indices(values):
    first, ties = {}, []
    for i, g in enumerate(values):
        j = first.setdefault(g, i)
        if i != j:
            ties.append((j, i))
    return tuple(ties)


def catalog(panels, physical, steps=GLYPHS):
    rows = placements(panels)
    positions = geometry(physical, len(RANK), len(MAXIM))
    assert {row.key: (row.rank_glyphs, row.maxim_glyphs) for row in rows} == glyph_windows(physical, positions)
    catalog = []
    for row in rows:
        a, b = row.rank_start, row.maxim_start
        glyphs = row.rank_glyphs + row.maxim_glyphs
        clocks = tuple(range(a, a+len(RANK))) + tuple(range(b, b+len(MAXIM)))
        for step in steps:
            values = tuple((g - step*t) % SIZE for g, t in zip(glyphs, clocks))
            catalog.append(Corrected(row.key, step, values, tied_indices(values)))
    return tuple(catalog), positions


def score_fast(rows, branches, names):
    groups = defaultdict(list)
    for row in rows:
        if all(names[i] == names[j] for i, j in row.ties):
            chart = dict(zip(row.values, names))
            groups[(row.key[0], row.step)].append((row, chart))

    score = 0
    qualified = []
    for group in groups.values():
        for train, chart in group:
            for held, held_chart in group:
                if branches[train.key[1]] == branches[held.key[1]]:
                    continue
                overlap = chart.keys() & held_chart.keys()
                if any(chart[g] != held_chart[g] for g in overlap):
                    continue
                predicted = sum(g in chart for g in held.values[len(RANK):])
                score = max(score, predicted)
                qualified.append((train.key, held.key, train.step, predicted))
    return score, qualified


def replay_score(rows, branches, names):
    local = defaultdict(list)
    for row in rows:
        chart = {}
        for glyph, letter in zip(row.values, names):
            known = chart.setdefault(glyph, letter)
            if known != letter:
                break
        else:
            local[(row.key[0], row.step)].append((row, chart))

    score, qualified = 0, []
    for group in local.values():
        for train, chart in group:
            for held, _ in group:
                if branches[train.key[1]] == branches[held.key[1]]:
                    continue
                corrected = [chart.get(g, letter) for g, letter in zip(held.values, names)]
                if any(a != b for a, b in zip(corrected, names)):
                    continue
                predicted = len([g for g in held.values[len(RANK):] if g in chart])
                score = max(score, predicted)
                qualified.append((train.key, held.key, train.step, predicted))
    return score, qualified


def verified_score(rows, branches, names):
    one = score_fast(rows, branches, names)
    two = replay_score(rows, branches, names)
    assert one == two
    return one


def class_null(maxim):
    groups = defaultdict(list)
    for letter, count in sorted(Counter(maxim).items()):
        groups[count].append(letter)
    choices = []
    for _, group in sorted(groups.items()):
        fixed_names = [c for c in group if c in RANK]
        interchangeable = sorted(set(group) - set(fixed_names))
        group_profiles = []
        for targets in permutations(group, len(fixed_names)):
            # Give each selected equality class a rank name and canonicalize all other names.
            rename = dict(zip(targets, fixed_names))
            rest = sorted(set(group) - set(targets))
            rename.update(zip(rest, interchangeable))
            group_profiles.append(rename)
        choices.append(group_profiles)
    for whole in product(*choices):
        rename = {}
        for group in whole:
            rename.update(group)
        yield "".join(rename[c] for c in maxim)


def record_cells(physical, coordinates, locations, train, held, step):
    source = evidence(physical, coordinates, locations, train, RANK, MAXIM)
    target = evidence(physical, coordinates, locations, held, RANK, MAXIM)
    chart = {}
    for is_held, calls in ((False, source), (True, target)):
        for cell in calls:
            corrected = (cell["glyph"] - step * cell["body"]) % SIZE
            prebound = corrected in chart
            cell["corrected_glyph"] = corrected
            cell["prebound_in_training"] = is_held and prebound
            if is_held and prebound:
                assert chart[corrected] == cell["letter"]
            if not is_held:
                chart[corrected] = cell["letter"]
    return source, target


def controls(panels, coordinates, shapes):
    rng = Random(CONTROL_SEED)
    text = RANK + MAXIM
    alphabet = sorted(set(text))
    results = []
    for arm in ARMS:
        for index, u in enumerate(WIDTHS):
            v = WIDTHS[(index + 1) % len(WIDTHS)]
            advances = (0, *rng.sample(GLYPHS[1:], 2))
            for k, step in enumerate(advances):
                codes = rng.sample(GLYPHS, 2 * len(alphabet))
                chart = dict(zip(alphabet, codes))
                aliases = dict(zip(alphabet, codes[len(alphabet):]))
                a = (index + k) % len(panels)
                b = (a + k + 1) % len(panels)
                keys, planted = [], list(panels)
                for side, (i, width) in enumerate(((a, u), (b, v))):
                    base = panels[i]
                    row = next(item for item in placements((base,)) if item.arm == arm and item.rank_start == width)
                    key = arm, i, width, row.maxim_start
                    keys.append(key)
                    glyphs = [base[0].glyph, 66, 5] + rng.choices(GLYPHS, k=len(base) - 3)
                    for start, literal in ((width, RANK), (row.maxim_start, MAXIM)):
                        for off, letter in enumerate(literal):
                            t = start + off
                            binding = aliases if side and literal == MAXIM and off < 12 else chart
                            glyphs[t+1] = (binding[letter] + step*t) % SIZE
                    planted[i] = tuple(revalue(cell, g) for cell, g in zip(base, glyphs))
                if planted[a][3].glyph == planted[b][3].glyph:
                    i = a if u > 2 else b
                    panel = list(planted[i])
                    panel[3] = revalue(panel[3], (panel[3].glyph + 1) % SIZE)
                    planted[i] = tuple(panel)
                # Filler panels keep the two shared opening values, so the first split is at body 2.
                for i, panel in enumerate(planted):
                    if i not in (a, b):
                        pinned = list(panel)
                        pinned[2] = revalue(pinned[2], 5)
                        planted[i] = tuple(pinned)
                rebuilt = tuple(reconstitute(panel, pos, shape)
                                for panel, pos, shape in zip(planted, coordinates, shapes))
                rows, locations = catalog(planted, rebuilt, (step,))
                boundary, branches = branch_labels(planted)
                assert boundary == 2 and branches[a] != branches[b]
                _, transfers = verified_score(rows, branches, text)
                designated = (keys[0], keys[1], step, 20)
                assert designated in transfers
                source, target = record_cells(rebuilt, coordinates, locations, *keys, step)
                for side, cells in enumerate((source, target)):
                    for cell in cells:
                        changed = side and cell["field"] == "maxim" and cell["body"] - keys[1][3] < 12
                        binding = aliases if changed else chart
                        assert cell["corrected_glyph"] == binding[cell["letter"]]
                seen = defaultdict(set)
                for cell in source + target:
                    seen[cell["letter"]].add(cell["corrected_glyph"])
                assert any(len(options) > 1 for options in seen.values())

                # Preserve the first fork even when the held rank begins at body cell 2.
                first, second = sorted({chart[c] for c in RANK if c != RANK[0]})[:2]
                substitute = {first: second, second: first}
                mutated = list(planted[b])
                for cell in target:
                    g, t = cell["corrected_glyph"], cell["body"]
                    if g in substitute:
                        raw = t + 1
                        mutated[raw] = revalue(mutated[raw], (substitute[g] + step*t) % SIZE)
                planted[b] = tuple(mutated)
                physical = (*rebuilt[:b], reconstitute(planted[b], coordinates[b], shapes[b]), *rebuilt[b+1:])
                bad_rows, _ = catalog(planted, physical, (step,))
                assert branch_labels(planted) == (boundary, branches)
                adverse_score, adverse_transfers = verified_score(bad_rows, branches, text)
                assert not any((train, held) in (tuple(keys), tuple(reversed(keys)))
                               for train, held, _, _ in adverse_transfers)
                assert any(row.key == keys[1] and all(text[i] == text[j] for i, j in row.ties)
                           for row in bad_rows)
                results.append({"geometry": keys, "step": step, "positive_predicted_cells": 20,
                                "adverse_menu_maximum": adverse_score})
    return results


def main():
    before = perf_counter()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True, help="UTC from date -u")
    args = parser.parse_args()
    indexed = load_csv()
    physical, coordinates, shapes = load_physical()
    assert indexed == physical
    qualified = controls(physical, coordinates, shapes)
    rows, locations = catalog(indexed, physical)
    tables = rotations(max(map(len, indexed)) - 1)
    for row in rows:
        corrected = tuple(tables[row.step][raw - 1][physical[row.key[1]][raw].glyph]
                          for part in locations[row.key] for raw in part)
        assert row.values == corrected
    _, branches = branch_labels(indexed)
    actual, pairs = verified_score(rows, branches, RANK + MAXIM)
    maxima = []
    for train, held, step, score in pairs:
        if score == actual:
            source, target = record_cells(physical, coordinates, locations, train, held, step)
            maxima.append({"train": train, "held": held, "step": step,
                           "source": source, "target": target})

    rng = Random(SHUFFLE_SEED)
    full_hist = Counter()
    for _ in range(SHUFFLES):
        characters = list(MAXIM)
        rng.shuffle(characters)
        value, _ = verified_score(rows, branches, RANK + "".join(characters))
        full_hist[value] += 1
    conditional = list(class_null(MAXIM))
    assert len(conditional) == len(set(conditional)) == 336
    assert MAXIM in conditional
    shape_hist = Counter()
    for maxim in conditional:
        assert Counter(maxim) == Counter(MAXIM)
        assert tied_indices(maxim) == tied_indices(MAXIM)
        value, _ = verified_score(rows, branches, RANK + maxim)
        shape_hist[value] += 1
    full_tail = 1 + sum(n for value, n in full_hist.items() if value >= actual)
    shape_tail = sum(n for value, n in shape_hist.items() if value >= actual)
    receipt = {"started_utc": args.started_utc, "seconds": perf_counter() - before,
               "freeze_sha256": freeze_digest("homophones_freeze.md"), "control_seed": CONTROL_SEED,
               "controls": qualified, "rows": len(rows), "exact_transfers": len(pairs),
               "maximum_held_maxim_predictions": actual, "maxima": maxima,
               "position_null": {"seed": SHUFFLE_SEED, "histogram": full_hist,
                                 "tail": [full_tail, SHUFFLES + 1]},
               "rank_link_null": {"histogram": shape_hist, "tail": [shape_tail, len(conditional)]}}
    (RESULTS / "homophones.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print("seconds", receipt["seconds"], "controls", len(qualified), "rows", len(rows), "exact pairs",
          len(pairs), "Eye maximum", actual, "position tail", full_tail, "rank-link tail", shape_tail)
    print("main null hist", full_hist, "conditional null hist", shape_hist,
          "adverse max", max(case["adverse_menu_maximum"] for case in qualified))


if __name__ == "__main__":
    main()
