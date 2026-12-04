"""Verify all atlas-side opportunities and null invariants independently."""

from collections import Counter
from itertools import combinations, product
import time

from catalogue import atlas_rows
from linked import LABELS, MODES, ORDER
from run import GEN, RESULTS, dump, load, no_double, utc
from verify import independent_mask, physical_bodies


def expected_positions(legs, side):
    return [range(lo - 4, lo) if side == "left" else range(hi, hi + 4)
            for _, lo, hi in legs]


def map_opportunities(panel, legs, halos):
    a, b = [panel[body][lo:hi] for body, lo, hi in legs]
    arrows = set(zip(a, b))
    assert len(arrows) == len(set(a)) == len(set(b))
    strict = []
    for cuts in product(*(list(zip(positions, list(positions)[1:])) for positions in halos)):
        retained = [
            [panel[body][i] for i in halo if i not in cut]
            for (body, _, _), halo, cut in zip(legs, halos, cuts)
        ]
        aligned = frozenset(zip(*retained))
        if len(aligned) == 2 and aligned <= arrows:
            expect, avoid = set(), set(a + b)
            for (body, _, _), halo, cut in zip(legs, halos, cuts):
                at = panel[body]
                expect.add(at[cut[0]])
                avoid.update(at[i] for i in halo if i != cut[0])
            strict.append((expect, avoid))
    return arrows, strict


def literal_pass(panel, legs, halos, arrows, pool, mode):
    predictions = []
    for (body, lo, hi), halo in zip(legs, halos):
        body_values = panel[body]
        blocks = independent_mask(body_values, set(pool), mode)
        if blocks is None:
            return None
        dropped = {i for start, stop in blocks for i in range(start, stop)}
        if dropped.intersection(range(lo, hi)):
            return None
        selected = [(start, stop) for start, stop in blocks if dropped.intersection(range(start, stop)).intersection(halo)]
        if len(selected) != 1 or len(dropped.intersection(halo)) != 2:
            return None
        start, stop = selected[0]
        if not set(range(start, stop)).issubset(halo):
            return None
        kept = sorted(set(halo) - dropped)
        predictions.append({"block": [start, stop], "positions": kept,
                            "glyphs": [body_values[i] for i in kept]})
    paired = sorted(set(zip(*(row["glyphs"] for row in predictions))))
    if len(paired) == 2 and set(paired) <= arrows:
        return {"pool": list(pool), "legs": predictions, "arrows": [list(arrow) for arrow in paired]}
    return None


def screen_replay(panel, rows, expected, tally):
    success = {mode: {} for mode in MODES}
    for name, (legs, _) in rows.items():
        for side in ("left", "right"):
            key = f"{name}/{side}"
            halos = expected_positions(legs, side)
            reported = expected["states"][key]
            if any(min(halo) < 0 or max(halo) >= len(panel[body])
                   for halo, (body, _, _) in zip(halos, legs)):
                assert reported["physical_placements"] == 0
                continue
            tally["sides"] += 1
            tally["placement_checks"] += 9
            assert reported["physical_placements"] == 9
            arrows, hits = map_opportunities(panel, legs, halos)
            assert reported["core_placements"] == len(hits)
            if not hits:
                assert all(not reported[mode] for mode in MODES) and reported["pool_shortlist"] == 0
                continue
            shortlist = []
            for codes in combinations(LABELS, 3):
                reserve = set(codes)
                if any(required.issubset(reserve) and reserve.isdisjoint(avoid) for required, avoid in hits):
                    shortlist.append(codes)
            tally["triples"] += 91_881
            assert len(shortlist) == reported["pool_shortlist"]
            for mode in MODES:
                results = [literal_pass(panel, legs, halos, arrows, pool, mode) for pool in shortlist]
                tally["parser_calls"] += len(results)
                assert [row for row in results if row is not None] == reported[mode]
                for row in results:
                    if row is not None:
                        coords = [(body, min(lo, min(halo)), max(hi, max(halo) + 1))
                                  for (body, lo, hi), halo in zip(legs, halos)]
                        success[mode].setdefault(tuple(row["pool"]), []).append((key, coords))
    for mode in MODES:
        maximum = 0
        for results in success[mode].values():
            count = 0
            for (_, coords_a), (_, coords_b) in combinations(results, 2):
                count += all(a != b or hi_a <= lo_b or hi_b <= lo_a
                             for a, lo_a, hi_a in coords_a for b, lo_b, hi_b in coords_b)
            maximum = max(maximum, count)
        assert expected["totals"][mode]["disjoint_side_pairs_max"] == maximum
        assert expected["totals"][mode]["sides"] == len({key for rs in success[mode].values() for key, _ in rs})


def main():
    started = time.perf_counter()
    cpu = time.process_time()
    panel, _ = physical_bodies()
    catalogue = load(RESULTS / "catalogue.json")
    generated = load(GEN / "catalogue_samples_and_stats.json")
    rows = atlas_rows()
    tally = Counter()
    fixed = {body: set() for body in ORDER}
    for occurrences, _ in rows.values():
        for body, lo, hi in occurrences:
            fixed[body].update(range(lo, hi))
    screen_replay(panel, rows, catalogue["eye"], tally)
    stats = generated["stats"]
    assert len(generated["samples"]) == len(stats) == catalogue["null"]["draws"] == 399
    for sample, score in zip(generated["samples"], stats):
        for body in ORDER:
            assert sorted(sample[body]) == sorted(panel[body])
            assert no_double(sample[body])
            assert [sample[body][i] for i in fixed[body]] == [panel[body][i] for i in fixed[body]]
            tally["null_body_replays"] += 1
        screen_replay(sample, rows, score, tally)
    observed = catalogue["eye"]["totals"]["linked"]["disjoint_side_pairs_max"]
    extreme = sum(row["totals"]["linked"]["disjoint_side_pairs_max"] >= observed for row in stats)
    assert catalogue["null"]["extreme"] == extreme
    receipt = {"checks": dict(tally), "utc": utc(), "seconds": time.perf_counter() - started,
               "cpu_seconds": time.process_time() - cpu}
    dump(RESULTS / "replay_catalogue.json", receipt)
    print(receipt, flush=True)


if __name__ == "__main__":
    main()
