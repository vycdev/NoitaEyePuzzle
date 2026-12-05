"""Shared homophonic crib transport across charter-class subsets."""

import argparse
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations, product
import json
from math import prod
from pathlib import Path
from random import Random
from time import perf_counter

import advances
import homophones as homo
import replay
import run
import screen


PLANT_SEED = 343226613
SOURCE_SEED = 343226614
COLUMN_SEED = 343226615
MOD = screen.SIZE
SEPARATE = "bare/independent-native-seams"
TRAIN_GROUPS = tuple(group for n in range(2, 7) for group in combinations(range(6), n))
HOLD_PAIRS = tuple(combinations(range(6, 9), 2))


@dataclass(frozen=True)
class Window:
    panel: int
    start: int
    raw: tuple
    corrected: tuple
    names: tuple

    @property
    def raw_cells(self):
        return tuple(enumerate(self.raw, self.start))


def make_menu(packet):
    location_lists = []
    for panel in packet:
        region = {}
        for name, spans in advances.geometry(panel).items():
            if name.startswith("bare/"):
                region[name] = (spans[0][1],)
        region[SEPARATE] = tuple(start[0] for name, start in region.items() if "/seam-" in name)
        location_lists.append(region)
    return {
        label: tuple(region.get(label, ()) for region in location_lists)
        for label in sorted({name for panel in location_lists for name in panel})
    }


def all_windows(packet, labels, menu):
    table = {}
    for n, panel in enumerate(packet):
        starts = sorted({t for layout in menu.values() for t in layout[n]})
        for t in starts:
            values = tuple(panel[i + 1].glyph for i in range(t, t + len(labels)))
            equations = tuple((time, glyph, letter, True)
                              for time, glyph, letter in zip(range(t, t + len(values)), values, labels))
            allowed = homo.allowed(equations)
            for a in range(MOD):
                chart, _ = homo.fit(equations, a)
                assert (chart is not None) == bool((allowed >> a) & 1)
                if chart is not None:
                    corrected = tuple((glyph - time * a) % MOD for time, glyph in enumerate(values, t))
                    table[n, t, a] = Window(n, t, values, corrected, tuple(sorted(chart.items())))
    return table


def single_chart(windows):
    combined = {}
    for case in windows:
        for rank, letter in case.names:
            if combined.setdefault(rank, letter) != letter:
                return None
    return combined


def predictions(train, hold):
    trained_ranks = {rank for w in train for rank, _ in w.names}
    trained_clocks = {entry for w in train for entry in w.raw_cells}
    forecasts = [rank for rank in hold.corrected if rank in trained_ranks]
    novel = {rank for row, rank in zip(hold.raw_cells, hold.corrected)
             if row not in trained_clocks and rank in trained_ranks}
    return (len(forecasts), len(novel))


def direct_folds(pool):
    before_novelty, with_novelty = {}, {}
    for group in TRAIN_GROUPS:
        if not all(pool[n] for n in group):
            continue
        for trains in product(*(pool[n] for n in group)):
            # Use only the selected training equations when naming predictions.
            frozen = single_chart(trains)
            if frozen is None:
                continue
            for pair in HOLD_PAIRS:
                for holds in product(*(pool[n] for n in pair)):
                    if single_chart(trains + holds) is None:
                        continue
                    check = tuple(predictions(trains, w) for w in holds)
                    if min(forecast for forecast, _ in check) < 6:
                        continue
                    key = tuple((w.panel, w.start) for w in trains + holds)
                    before_novelty[key] = check
                    if min(novel for _, novel in check) >= 3:
                        with_novelty[key] = check
    return before_novelty, with_novelty


def pairwise_folds(pool, alphabet, advance, spelling, length):
    all_nodes = tuple(w for group in pool for w in group)
    maps = {w: dict(w.names) for w in all_nodes}
    adjacent = {
        frozenset((left, right)) for left, right in combinations(all_nodes, 2)
        if left.panel != right.panel
        and not any(maps[right].get(rank, name) != name for rank, name in maps[left].items())
    }
    independent = {}
    rotations = None
    for i, j in HOLD_PAIRS:
        for left, right in product(pool[i], pool[j]):
            if frozenset((left, right)) not in adjacent:
                continue
            potential = [w for w in all_nodes if w.panel < 6
                         and all(frozenset((w, chosen)) in adjacent for chosen in (left, right))]
            for train in cliques(potential, adjacent):
                if len(train) < 2:
                    continue
                rows = [
                    (w.panel, t, glyph, c, rank)
                    for w in train for (t, glyph), c, rank in zip(w.raw_cells, spelling, w.corrected)
                ]
                scores = []
                for hold in (left, right):
                    seen = []
                    for (t, glyph), c, rank in zip(hold.raw_cells, spelling, hold.corrected):
                        compatible = [item for item in rows if item[4] == rank and item[3] == c]
                        if compatible:
                            seen.append((rank, all(known[1:3] != (t, glyph) for known in compatible)))
                    scores.append((len(seen), len({rank for rank, unseen_clock in seen if unseen_clock})))
                if min(count for count, _ in scores) < 6:
                    continue
                if rotations is None:
                    rotations = replay.rotation_views(alphabet, length, advance)
                # Re-emit the full compatible cohort independently of the clique edges.
                all_fold = train + (left, right)
                equations = tuple(
                    (t, glyph, c, True) for w in all_fold for (t, glyph), c in zip(w.raw_cells, spelling)
                )
                rebuilt = homo.ranks_by_rotation(equations, rotations)
                assert homo.replay_fit(equations, rebuilt, rotations) is not None
                assert rebuilt == sum((w.corrected for w in all_fold), ())
                key = tuple((w.panel, w.start) for w in all_fold)
                independent[key] = tuple(scores)
    return independent


def cliques(nodes, edges, prior=()):
    for i, first in enumerate(nodes):
        complete = prior + (first,)
        yield complete
        compatible = [next_node for next_node in nodes[i + 1:] if frozenset((first, next_node)) in edges]
        yield from cliques(compatible, edges, complete)


def evaluate(packet, menu, source, detailed=False):
    compact = screen.normalize((source,))[0]
    assert compact == source.replace(" ", "")
    alpha = tuple(range(MOD))
    width = max(map(len, packet)) - 1
    windows = all_windows(packet, compact, menu)
    result = {"score": (0, 0), "without_novelty": 0, "with_novelty": 0, "top": []}
    by_geometry = {}
    for geometry, placement in menu.items():
        seen = Counter()
        for a in range(MOD):
            pool = tuple(tuple(windows[n, t, a] for t in ts if (n, t, a) in windows)
                         for n, ts in enumerate(placement))
            if sum(bool(c) for c in pool[:6]) < 2 or sum(bool(c) for c in pool[6:]) < 2:
                continue
            raw, corrected = direct_folds(pool)
            assert raw == pairwise_folds(pool, alpha, a, compact, width)
            assert corrected == {fold: scores for fold, scores in raw.items()
                                 if min(novel for _, novel in scores) >= 3}
            result["without_novelty"] += len(raw)
            result["with_novelty"] += len(corrected)
            seen["without_novelty"] += len(raw)
            seen["with_novelty"] += len(corrected)
            for fold, held_scores in corrected.items():
                score = (len(fold) - 2, min(novel for _, novel in held_scores))
                if score > result["score"]:
                    result["score"] = score
                    result["top"] = []
                if detailed and score == result["score"]:
                    result["top"].append({
                        "geometry": geometry, "advance": a,
                        "fold": [(screen.SHORT_NAMES[n], t) for n, t in fold],
                        "held_predictions_and_novelty": held_scores,
                    })
        by_geometry[geometry] = dict(seen)
    return {**result, "geometries": by_geometry} if detailed else result


def make_controls(template, coordinates, shapes, menu):
    rng = Random(PLANT_SEED)
    text = advances.PREAMBLE
    letters = sorted(set(text))
    counts = Counter(text)
    result = []
    for k in range(24):
        width = 2 + k % 2
        train = tuple(sorted((k + j) % 6 for j in range(width)))
        hold = (6, 7)
        a = (31 * k + 7) % MOD
        geometry = ("bare/frame", "bare/after-title", "bare/seam-1", SEPARATE)[k % 4]
        if k >= 12 and geometry == SEPARATE:
            geometry = "bare/seam-2"
        slots = rng.sample(range(MOD), 2 * len(letters))
        chart = {c: (slots[2*g], slots[2*g+1]) for g, c in enumerate(letters)}
        starts = {}
        for j, n in enumerate(train + hold):
            possible = menu[geometry][n]
            starts[n] = possible[j % 2] if geometry == SEPARATE else possible[0]
        base, negative = [], []
        for n, panel in enumerate(template):
            if n not in starts:
                filler = run.filler(rng, tuple(range(MOD)), len(panel), {1: 66})
                empty = replay.reconstitute(panel, filler, coordinates[n], shapes[n])
                base.append(empty)
                negative.append(empty)
                continue
            t0 = starts[n]
            true, adverse = {1: 66}, {1: 66}
            seen = Counter()
            for t, letter in enumerate(text, t0):
                parity = seen[letter] % 2
                seen[letter] += 1
                repeated = counts[letter] > 1
                alias = 1 - parity if n in hold and repeated else parity
                true[t + 1] = (chart[letter][alias] + a * t) % MOD
                altered = {"Q": "N", "N": "Q"}.get(letter, letter) if n in hold and k < 12 else letter
                alias = parity if n in hold and k >= 12 else alias
                adverse[t + 1] = (chart[altered][alias] + a * t) % MOD
            emitted = run.filler(rng, tuple(range(MOD)), len(panel), true)
            base.append(replay.reconstitute(panel, emitted, coordinates[n], shapes[n]))
            for raw, value in adverse.items():
                emitted[raw] = value
            negative.append(replay.reconstitute(panel, emitted, coordinates[n], shapes[n]))
            for output, known in ((base, true), (negative, adverse)):
                assert all(output[-1][r].glyph == value for r, value in known.items())
        chosen = {n: (starts[n],) if n in starts else () for n in range(9)}
        only_plant = {"plant": tuple(chosen.values())}
        positive = evaluate(base, menu, screen.LITERALS[1])
        split = evaluate(negative, menu, screen.LITERALS[1])
        planted_bad = evaluate(negative, only_plant, screen.LITERALS[1], detailed=True)
        expected = [(screen.SHORT_NAMES[n], starts[n]) for n in train + hold]
        # Replay the challenged target at exactly its supplied slope, without selecting alternatives.
        for inputs, changed in ((base, False), (negative, True)):
            table = all_windows(inputs, text, only_plant)
            axis = tuple((table[n, starts[n], a],) if n in starts else () for n in range(9))
            raw, novel = direct_folds(axis)
            target_fold = tuple((n, starts[n]) for n in train + hold)
            if not changed:
                assert target_fold in novel
            else:
                assert target_fold not in novel and (target_fold in raw) == (k >= 12)
        result.append({
            "case": k, "geometry": geometry, "advance": a, "target_panels_and_starts": expected,
            "positive": positive["score"], "adverse": split["score"],
            "adverse_target_menu": planted_bad["score"],
        })
    return result


def nominal_folds(menu):
    return MOD * sum(
        prod(len(choices[n]) for n in train + pair)
        for choices in menu.values() for train in TRAIN_GROUPS for pair in HOLD_PAIRS
    )


def nulls(packet, menu, observed):
    sources, columns = Random(SOURCE_SEED), Random(COLUMN_SEED)
    end = max(t for choices in menu.values() for cells in choices for t in cells) + len(advances.PREAMBLE)
    alphabet = tuple(range(MOD))
    scores = {"source": [], "columns": []}
    movement = []
    original = screen.LITERALS[1]
    for _ in range(399):
        decoy = " ".join(run.shuffle_word(sources, w) for w in original.split())
        shuffled, changes, attempts = homo.glyph_column_shuffle(packet, columns, end, alphabet)
        movement.append((changes, attempts))
        for name, pool, spelling in (("source", packet, decoy), ("columns", shuffled, original)):
            graded = evaluate(pool, menu, spelling)
            scores[name].append((graded["score"], graded["without_novelty"], graded["with_novelty"]))
    return {
        "resamples": scores, "column_changes_and_attempts": movement,
        "inclusive_tails": {name: [1 + sum(score >= observed for score, _, _ in rows), 400]
                            for name, rows in scores.items()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True)
    args = parser.parse_args()
    clock = perf_counter()
    protocol = run.NOTE.read_text(encoding="utf-8").split("### Follow-up 7 — ", 1)[1]
    protocol = protocol.split("\n### Follow-up 7 outcome", 1)[0]
    packet = screen.load_csv()
    physical, coordinates, shapes = replay.load_physical()
    assert packet == physical
    menu = make_menu(packet)
    assert menu == make_menu(physical)
    for n, panel in enumerate(physical):
        advances.verify_geometry(panel, advances.geometry(packet[n]))
    controls = make_controls(packet, coordinates, shapes, menu)
    qualification = {
        "positive": sum(bool(row["positive"][0]) for row in controls),
        "adverse": sum(bool(row["adverse"][0]) for row in controls),
    }
    observed = evaluate(packet, menu, screen.LITERALS[1], detailed=True)
    print(json.dumps({"qualification": qualification, "observed": observed}), flush=True)
    reference = nulls(packet, menu, observed["score"])
    result = {
        "started_utc": args.started_utc, "elapsed_seconds": perf_counter() - clock,
        "protocol_sha256": sha256(protocol.encode("utf-8")).hexdigest(),
        "script_sha256": run.digest(Path(__file__)),
        "input_sha256": {name: run.digest(screen.DATA / name) for name in ("trigrams.csv", "messages.json")},
        "seeds": {"controls": PLANT_SEED, "source": SOURCE_SEED, "columns": COLUMN_SEED},
        "nominal_folds": nominal_folds(menu),
        "controls": controls, "qualification": qualification, "eye": observed, "nulls": reference,
    }
    run.write_receipt("cohorts.json", result)
    print(json.dumps({"tails": reference["inclusive_tails"], "seconds": result["elapsed_seconds"]}))


if __name__ == "__main__":
    main()
