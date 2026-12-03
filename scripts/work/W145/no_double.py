"""Audit whether requiring no doubles in the forecast changes chart-oracle coverage."""

import argparse
from collections import Counter
from itertools import permutations
from time import process_time

from audit import all_keys, load_sealed
from enumerate_keys import complete_keys
from followup_review import open_omitted
from reveal import compare
from settings import ORDER, RESULTS, chart_rows, rng_for, write_json
from verify import AuditLimit, direct_partial, independent_assignments, rank_groups, replay_physical

TOTAL_CPU = 250
PACKET_CPU = 6
NODES = 250_000


class Budget:
    def __init__(self, deadline):
        self.deadline = deadline
        self.nodes = 0

    def check_time(self):
        if process_time() >= self.deadline:
            raise AuditLimit

    def visit(self):
        self.nodes += 1
        if self.nodes > NODES:
            raise AuditLimit
        self.check_time()


def possible_paths(chart, ranks, key, windows, budget):
    p = len(chart)
    glyph_of = {rank: glyph for glyph, rank in enumerate(chart)}
    free = set(range(p)) - set(ranks.values())
    suffixes = [w["names"][len(w["glyphs"]) - 1:] for w in windows]
    starts = [chart[w["glyphs"][-1]] for w in windows]

    def advance(index, step, state, mapping, available, previous, current):
        budget.check_time()
        if step == len(suffixes[index]):
            advanced = (*previous, current)
            if index + 1 == len(suffixes):
                yield advanced, mapping
                return
            yield from advance(index + 1, 0, starts[index + 1], mapping, available, advanced, ())
            return
        name = suffixes[index][step]
        fresh = name not in mapping
        choices = sorted(available) if fresh else [mapping[name]]
        for rank in choices:
            moved = (state + key[(rank - state) % p]) % p
            if moved == state:
                continue
            placements = mapping | {name: rank} if fresh else mapping
            remains = available - {rank} if fresh else available
            yield from advance(index, step + 1, moved, placements, remains, previous,
                               (*current, glyph_of[moved]))

    yield from advance(0, 0, starts[0], ranks, free, (), ())


def store_path(paths, ranks, key, counts, witnesses):
    keep = False
    for new_path, window in zip(paths, counts):
        for glyph, domain in zip(new_path, window):
            keep |= len(domain) < 2 and glyph not in domain
            domain.add(glyph)
    if keep:
        witnesses.add((tuple(sorted(ranks.items())), key))


def enumerate_legal(chart, windows, deadline):
    rows = chart_rows(windows, chart)
    groups, cause = rank_groups(rows, len(chart))
    assert not cause
    domains = [[set() for _ in range(8)] for _ in windows]
    witnesses = set()
    budget = Budget(deadline)
    closed = True
    legal = checked = 0
    try:
        for ranks in independent_assignments(groups, deadline):
            partial = direct_partial(rows, ranks, len(chart))
            for theta in complete_keys(partial, len(chart), budget):
                checked += 1
                accepted = False
                for path, full_ranks in possible_paths(chart, ranks, theta, windows, budget):
                    accepted = True
                    store_path(path, full_ranks, theta, domains, witnesses)
                legal += accepted
    except AuditLimit:
        closed = False
    return closed, domains, witnesses, checked, legal, budget.nodes


def replay_all(chart, windows, witnesses, domains):
    count = 0
    independent = [[set() for _ in row] for row in domains]
    for ranks, key in witnesses:
        forecasts = replay_physical(chart, windows, {"ranks": ranks, "key": bytes(key).hex()}, suffix=True)
        for window, path, supports in zip(windows, forecasts, independent):
            extended = [window["glyphs"][-1], *path]
            assert all(s != t for s, t in zip(extended, extended[1:]))
            for glyph, support in zip(path, supports):
                support.add(glyph)
            count += len(path)
    for expected, checked in zip(domains, independent):
        assert all(got <= original and min(len(got), 2) == min(len(original), 2)
                   for original, got in zip(expected, checked))
    return count


def show_unanimity(closed, domains, archived, have_witness):
    calls, possible = [], 0
    for per_window, old in zip(domains, archived):
        forecasts = []
        for support, (status, glyph) in zip(per_window, old):
            if status == "unanimous":
                assert not support or support == {glyph}
            if closed and len(support) == 1:
                forecasts.append(next(iter(support)))
            elif status == "unanimous" and have_witness:
                forecasts.append(glyph)
            else:
                forecasts.append(None)
            possible += len(support) <= 1
        calls.append(forecasts)
    return calls, possible


def oracle_check(deadline):
    totals = Counter()
    for p in (5, 7):
        keys = all_keys(p)
        for case in range(32):
            rng = rng_for(str(p), case, "independent-forecast", "no-double")
            theta = rng.choice(keys)
            chart = list(range(p))
            ranks = {0: 0, 1: rng.randrange(1, p)}
            starts = [rng.randrange(p) for _ in range(2)]
            windows = [{"glyphs": [start], "names": [rng.randrange(4) for _ in range(4)]} for start in starts]
            missing = sorted({b for w in windows for b in w["names"]} - set(ranks))
            unused = sorted(set(range(p)) - set(ranks.values()))
            bare, expected = set(), set()
            for placements in permutations(unused, len(missing)):
                decoded = ranks | dict(zip(missing, placements))
                truth = []
                for start, w in zip(starts, windows):
                    states = [start]
                    for name in w["names"]:
                        state = states[-1]
                        states.append((state + theta[(decoded[name] - state) % p]) % p)
                    truth.append(tuple(states))
                bare.add(tuple(path[1:] for path in truth))
                if all(s != t for path in truth for s, t in zip(path, path[1:])):
                    expected.add(tuple(path[1:] for path in truth))
            actual = {suffix for suffix, _ in possible_paths(chart, ranks, theta, windows, Budget(deadline))}
            assert expected == actual
            totals["tiny_cases"] += 1
            totals["tiny_cases_changing_domain"] += bare != expected
            totals["valid_paths"] += len(actual)
    assert totals["tiny_cases_changing_domain"]
    return dict(totals)


def evaluate(cohort, packet, case, record, deadline):
    i = record["menu"].index(case["fault"])
    existing = record["joined"][i]["projection"]["cells"]
    chart = case["chart"]
    windows = packet["windows"]
    complete, domains, witnesses, checked, legal, nodes = enumerate_legal(chart, windows, deadline)
    replayed = replay_all(chart, windows, witnesses, domains)
    forecasts, possible = show_unanimity(complete, domains, existing, bool(witnesses))
    dose = 28 if cohort == "main" else case["dose"]
    withheld = [w["glyphs"][dose + 1:dose + 9] for w in case["windows"]]
    result = compare(forecasts, withheld)
    original = compare([[g for _, g in w] for w in existing], withheld)
    assert not result["wrong"] and (not complete or witnesses and legal)
    if complete:
        assert all(g in domain for true, group in zip(withheld, domains) for g, domain in zip(true, group))
    return {"cohort": cohort, "language": case["language"], "case": case["case"],
            "dose": dose, "closed": complete, "keys_examined": checked, "no_double_keys_seen": legal,
            "known_correct_calls": result["correct"], "upper_calls": possible,
            "original_correct_calls": original["correct"], "nodes": nodes,
            "independent_witness_moves": replayed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("main_seal")
    parser.add_argument("depth_seal")
    args = parser.parse_args()
    start = process_time()
    tiny = oracle_check(start + TOTAL_CPU)
    cases = []
    for cohort, checksum in (("depth", args.depth_seal), ("main", args.main_seal)):
        public, seal = load_sealed(cohort, checksum)
        opened, _ = open_omitted(public, cohort)
        for label, case in opened["cases"].items():
            if cohort == "depth" and case["dose"] != 36 or cohort == "main" and case["arm"] != "shared":
                continue
            deadline = min(process_time() + PACKET_CPU, start + TOTAL_CPU)
            cases.append(evaluate(cohort, public["packets"][label], case, seal["packets"][label], deadline))
    totals = {}
    for cohort in ("main", "depth"):
        rows = [r for r in cases if r["cohort"] == cohort]
        assert len(rows) == 16
        totals[cohort] = {
            "closed": sum(r["closed"] for r in rows),
            "baseline_eight_calls": sum(r["original_correct_calls"] >= 8 for r in rows),
            "proved_eight_calls": sum(r["known_correct_calls"] >= 8 for r in rows),
            "possible_eight_calls": sum(r["upper_calls"] >= 8 for r in rows),
            "baseline_calls": sum(r["original_correct_calls"] for r in rows),
            "proved_calls": sum(r["known_correct_calls"] for r in rows),
            "possible_calls": sum(r["upper_calls"] for r in rows),
            "independent_witness_moves": sum(r["independent_witness_moves"] for r in rows),
        }
    main_counts = totals["main"]
    threshold = main_counts["baseline_eight_calls"] + 3
    decision = ("MET" if main_counts["proved_eight_calls"] >= threshold else
                "FAILED" if main_counts["possible_eight_calls"] < threshold else "UNKNOWN")
    output = {"tiny": tiny, "totals": totals, "short_gain_rule": decision,
              "cases": cases, "cpu_seconds": process_time() - start}
    write_json(RESULTS / "no_double_receipt.json", output)
    print(tiny)
    print(totals)
    print(f"{decision} after {output['cpu_seconds']:.3f} CPU s")


if __name__ == "__main__":
    main()
