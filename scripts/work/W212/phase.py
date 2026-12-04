"""Carrier-order sensitivity of W148's equal-total comparison on fixed halos."""

from collections import Counter
import time

from linked import LABELS, MODES, ORDER, PAIRS, TRAIN, TRANSFER, panel_slice, select, transfer
from fit import maximal_runs, removed_blocks
from run import RESULTS, dump, make_plant, no_double, rng_for, utc
from verify import independent_mask


ARMS = ("early_double", "late_double", "singleton_only")
EVALUATED = {leg.body for legs in PAIRS.values() for leg in legs}


def slot_legal(original, slot, glyphs):
    start, stop = slot
    before, after = original[start - 1], original[stop]
    return no_double([before, *glyphs, after])


def build_arms(case):
    pair, expected = make_plant(f"phase-{case}")
    base = pair["linked"]
    rng = rng_for("phase-carrier", case)
    pool = expected["pool"]
    ordinary = [glyph for glyph in LABELS if glyph not in pool]
    arms = {arm: {body: values.copy() for body, values in base.items()} for arm in ARMS}
    for body, sequence in base.items():
        if body not in EVALUATED:
            continue
        prefix = (8, 16)
        suffix = (len(sequence) - 12, len(sequence) - 4)
        assert all(
            not set(range(*slot)).intersection(range(*interval)) for slot in (prefix, suffix)
            for legs in PAIRS.values() for leg in legs if leg.body == body
            for interval in (leg.core, leg.halo)
        )
        for _ in range(1000):
            p, q = rng.sample(pool, 2)
            fillers = rng.sample(ordinary, 5)
            stuffed = [rng.choice(pool), fillers[0], fillers[1], p, q, *fillers[2:]]
            clear = rng.sample(ordinary, 8)
            if all(slot_legal(sequence, slot, text) for slot in (prefix, suffix) for text in (stuffed, clear)):
                break
        else:
            raise RuntimeError(f"No matched carrier placement in case {case}, {body}")
        for _ in range(1000):
            single = [rng.choice(pool), *rng.sample(ordinary, 7)]
            if slot_legal(sequence, prefix, single):
                break
        else:
            raise RuntimeError(f"No singleton carrier placement in case {case}, {body}")
        for arm, head, tail in (("early_double", stuffed, clear),
                                ("late_double", clear, stuffed),
                                ("singleton_only", single, clear)):
            segments = arms[arm][body]
            segments[slice(*prefix)] = head
            segments[slice(*suffix)] = tail
            assert no_double(segments)
        assert Counter(arms["early_double"][body]) == Counter(arms["late_double"][body])
    return arms, expected


def exact(graded, name, truth):
    for registration, row in graded["trials"][name].items():
        if (row["reason"] != "pass"
                or [leg["kept"] for leg in row["legs"]] != truth["retained"][registration]):
            return False
    return True


def replay_schedule(panel, truth, arm, counts):
    pool = set(truth["pool"])
    for body in ORDER:
        if body not in EVALUATED:
            continue
        glyphs = panel[body]
        runs = maximal_runs(glyphs, pool)
        marks = [stop - start for start, stop in runs]
        total, length = sum(marks), len(marks)
        q, r = divmod(total, length)
        assert q == 1
        if arm == "singleton_only":
            assert all(mark == 1 for mark in marks) and not r
        else:
            assert r == 1 and marks.count(2) == 1
            assert (marks[-1] == 2) == (arm == "late_double")
        for mode in MODES:
            blocks = removed_blocks(glyphs, pool, mode)
            assert blocks == independent_mask(glyphs, pool, mode)
            assert blocks is not None
            skips = [end - stop for (_, end), (_, stop) in zip(blocks, runs)]
            assert sum(skips) == total
            if mode == "linked":
                assert skips == marks
            else:
                # With q=1, the leading 2R-S runs receive one filler.
                assert [i for i, size in enumerate(skips) if size == 1] == list(range(2 * length - total))
            counts["body_schedule_replays"] += 1


def main():
    started = time.perf_counter()
    cpu = time.process_time()
    counts = Counter()
    rows = []
    for case in range(1, 25):
        panels, truth = build_arms(case)
        results = {}
        for arm, panel in panels.items():
            replay_schedule(panel, truth, arm, counts)
            for legs in PAIRS.values():
                for leg in legs:
                    same = panels["early_double"][leg.body]
                    assert panel[leg.body][slice(*leg.core)] == same[slice(*leg.core)]
                    assert panel[leg.body][slice(*leg.halo)] == same[slice(*leg.halo)]
                    counts["retained_halo_and_core_checks"] += 1
            fitted = select(panel_slice(panel, TRAIN))
            transferred = transfer(panel_slice(panel, TRANSFER), fitted)
            linked = fitted["modes"]["linked"]["nominee"]
            constant = fitted["modes"]["constant"]["nominee"]
            results[arm] = {
                "linked_exact": linked is not None and list(linked) == truth["pool"]
                and exact(transferred, "linked", truth),
                "constant_exact": constant is not None and list(constant) == truth["pool"]
                and exact(transferred, "constant", truth),
                "constant_linked_pool_exact": linked is not None and list(linked) == truth["pool"]
                and exact(transferred, "constant_linked_pool", truth),
                "passes": transferred["passes"],
            }
        rows.append({"case": case, "arms": results})
    totals = {
        arm: {field: sum(row["arms"][arm][field] for row in rows)
              for field in ("linked_exact", "constant_exact", "constant_linked_pool_exact")}
        for arm in ARMS
    }
    qualified = all(row["linked_exact"] >= 18 for row in totals.values())
    predicted = (totals["early_double"]["constant_linked_pool_exact"] <= 2
                 and totals["late_double"]["constant_linked_pool_exact"] >= 18
                 and totals["singleton_only"]["constant_linked_pool_exact"] >= 18)
    receipt = {"cases": rows, "totals": totals, "checks": dict(counts),
               "informative": qualified, "prespecified_contrast": predicted,
               "utc": utc(), "seconds": time.perf_counter() - started,
               "cpu_seconds": time.process_time() - cpu}
    dump(RESULTS / "carrier_phase.json", receipt)
    print({k: v for k, v in receipt.items() if k != "cases"}, flush=True)


if __name__ == "__main__":
    main()
