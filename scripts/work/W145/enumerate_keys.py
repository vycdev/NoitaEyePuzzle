"""Independently enumerate complete legal keys and forecast domains for selected cases."""

import argparse
from collections import Counter
from time import process_time

from audit import all_keys, load_sealed
from followup_review import open_omitted
from settings import ORDER, RESULTS, chart_rows, write_json
from verify import AuditLimit, direct_partial, independent_assignments, rank_groups

TOTAL_CPU = 200
PACKET_CPU = 4
NODE_CAP = 200_000
KEY_CAP = 10_000


def set_bits(bits):
    while bits:
        bit = bits & -bits
        yield bit.bit_length() - 1
        bits ^= bit


class Budget:
    def __init__(self, deadline):
        self.deadline = deadline
        self.nodes = 0

    def visit(self):
        self.nodes += 1
        if self.nodes > NODE_CAP or self.nodes % 32 == 1 and process_time() >= self.deadline:
            raise AuditLimit

    def check_time(self):
        if process_time() >= self.deadline:
            raise AuditLimit


def complete_keys(partial, p, budget):
    used = (set(partial), set(partial.values()), {(y - d) % p for d, y in partial.items()})
    assert len({len(v) for v in used}) == 1
    free = [sorted(set(range(p)) - values) for values in used]
    z_choices = set(free[2])
    columns = [0] * (3 * p)
    triples = []
    for d in free[0]:
        for y in free[1]:
            z = (y - d) % p
            if z in z_choices:
                axes = (d, p + y, 2 * p + z)
                bit = 1 << len(triples)
                for col in axes:
                    columns[col] |= bit
                triples.append(axes)
    present = sum(1 << (offset * p + v) for offset, values in enumerate(free) for v in values)
    active = (1 << len(triples)) - 1
    impacts, overlaps = [], []
    for d, y, z in triples:
        impacts.append((1 << d) | (1 << y) | (1 << z))
        overlaps.append(columns[d] | columns[y] | columns[z])
    table = [partial.get(d, -1) for d in range(p)]

    def traverse(available, remaining):
        budget.visit()
        if not remaining:
            yield tuple(table)
            return
        smallest = len(triples) + 1
        choices = 0
        for col in set_bits(remaining):
            domain = columns[col] & available
            size = bin(domain).count("1")
            if size < smallest:
                smallest = size
                choices = domain
                if size == 0:
                    return
        for index in set_bits(choices):
            d, y, _ = triples[index]
            table[d] = y - p
            yield from traverse(available & ~overlaps[index], remaining ^ impacts[index])
            table[d] = -1

    yield from traverse(active, present)


def update_paths(chart, ranks, key, windows, domains, budget):
    p = len(chart)
    rank_to_glyph = {value: glyph for glyph, value in enumerate(chart)}
    free = set(range(p)) - set(ranks.values())
    for window, seen in zip(windows, domains):
        dose = len(window["glyphs"]) - 1
        names = window["names"][dose:]
        initial = chart[window["glyphs"][-1]]

        def traverse(step, state, mapping, available):
            budget.check_time()
            if step == len(names):
                return
            name = names[step]
            options = (mapping[name],) if name in mapping else available
            for b in options:
                target = (state + key[(b - state) % p]) % p
                seen[step].add(rank_to_glyph[target])
                if name in mapping:
                    traverse(step + 1, target, mapping, available)
                else:
                    traverse(step + 1, target, mapping | {name: b}, available - {b})

        traverse(0, initial, ranks, free)


def audit_small(deadline):
    totals = Counter()
    for p in (5, 7):
        keys = all_keys(p)
        partials = {()}
        for key in keys:
            for d in range(p):
                partials.add(((d, key[d]),))
                partials.add(tuple(sorted(((d, key[d]), ((d + 1) % p, key[(d + 1) % p])))))
        for entries in sorted(partials):
            expected = {key for key in keys if all(key[d] == y for d, y in entries)}
            emitted = list(complete_keys(dict(entries), p, Budget(deadline)))
            assert len(emitted) == len(set(emitted)) and set(emitted) == expected
            totals["partials"] += 1
            totals["completion_routes_replayed"] += len(emitted)
    return dict(totals)


def evaluate(cohort, packet, case, record, deadline):
    dose = 28 if cohort == "main" else case["dose"]
    chart = case["chart"]
    windows = packet["windows"]
    fields = chart_rows(windows, chart)
    domains = [[set() for _ in range(8)] for _ in windows]
    groups, cause = rank_groups(fields, ORDER)
    assert not cause
    budget = Budget(deadline)
    witnessed = 0
    feasible_ranks = set()
    keys = set()
    closed = True
    try:
        for ranks in independent_assignments(groups, deadline):
            partial = direct_partial(fields, ranks, ORDER)
            for key in complete_keys(partial, ORDER, budget):
                if witnessed == KEY_CAP:
                    raise AuditLimit
                witnessed += 1
                feasible_ranks.add(tuple(sorted(ranks.items())))
                keys.add(key)
                update_paths(chart, ranks, key, windows, domains, budget)
    except AuditLimit:
        closed = False
    checked = 0
    if closed:
        assert witnessed
        i = record["menu"].index(case["fault"])
        archived = record["joined"][i]["projection"]["cells"]
        for group, standard, original in zip(domains, archived, case["windows"]):
            ground = original["glyphs"][dose + 1:dose + 9]
            for values, (status, glyph), actual in zip(group, standard, ground):
                assert actual in values
                if status == "unanimous":
                    assert values == {glyph}
                elif status == "multiple":
                    assert len(values) > 1
                else:
                    continue
                checked += 1
    counts = [[len(values) for values in group] for group in domains]
    return {"cohort": cohort, "dose": dose, "language": case["language"], "case": case["case"],
            "closed": closed, "rank_key_count_or_lower_bound": witnessed,
            "observed_rank_count_or_lower_bound": len(feasible_ranks),
            "different_key_count_or_lower_bound": len(keys),
            "closed_heldout_checks": checked, "paths_per_cell_lower_bounds": counts,
            "cover_nodes": budget.nodes}


def summarize(cases):
    groups = {}
    for cohort, dose in (("main", 28), ("depth", 36), ("depth", 40)):
        matched = [r for r in cases if r["cohort"] == cohort and r["dose"] == dose]
        assert len(matched) == 16
        closed = [r for r in matched if r["closed"]]
        groups[f"{cohort}/{dose}"] = {
            "closed": len(closed),
            "exact_one_rank_key_pair": sum(r["rank_key_count_or_lower_bound"] == 1 for r in closed),
            "all_heldout_forced_despite_multiple_keys": sum(
                r["different_key_count_or_lower_bound"] > 1
                and all(size == 1 for window in r["paths_per_cell_lower_bounds"] for size in window)
                for r in closed
            ),
            "unique_observed_ranks_and_ambiguous_suffix": sum(
                r["observed_rank_count_or_lower_bound"] == 1
                and any(size > 1 for window in r["paths_per_cell_lower_bounds"] for size in window)
                for r in closed
            ),
            "matched_archived_cell_checks": sum(r["closed_heldout_checks"] for r in closed),
        }
    return groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("main_seal")
    parser.add_argument("depth_seal")
    args = parser.parse_args()
    start = process_time()
    tiny = audit_small(start + TOTAL_CPU)
    cases = []
    for cohort, checksum in (("depth", args.depth_seal), ("main", args.main_seal)):
        public, seal = load_sealed(cohort, checksum)
        opened, _ = open_omitted(public, cohort)
        for label, case in opened["cases"].items():
            if cohort == "depth" and case["dose"] not in (36, 40) or cohort == "main" and case["arm"] != "shared":
                continue
            deadline = min(process_time() + PACKET_CPU, start + TOTAL_CPU)
            cases.append(evaluate(cohort, public["packets"][label], case, seal["packets"][label], deadline))
    totals = summarize(cases)
    output = {"tiny": tiny, "totals": totals, "cases": cases, "cpu_seconds": process_time() - start}
    write_json(RESULTS / "completed_keys_receipt.json", output)
    print(tiny)
    print(totals)
    print(f"{output['cpu_seconds']:.3f} CPU s")


if __name__ == "__main__":
    main()
