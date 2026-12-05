"""Rebuild the archived witnesses from the independent source geometry."""

from collections import Counter, defaultdict
from copy import deepcopy
import csv
from itertools import combinations
import json
from math import comb
import re
import time

from frontier import MaskFrontier
from charge_tree import audit_tree
from minimax import replay_certificate
from physical_repair import replay_lower
from physical_tree import replay_tree
from screen import ANCHOR, RESULTS, ROOT, SIZE, save, utc

ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"


def source_catalogues():
    keys = {"E": "east", "W": "west"}
    panels = json.loads((ROOT / "data/derived/messages.json").read_text())["messages"]
    physical = {}
    for name, packet in panels.items():
        rows = packet["rows"]
        cells = []
        for r in range(0, len(rows), 2):
            top, bottom = rows[r:r + 2]
            for i in range(0, max(len(top), len(bottom)), 3):
                for coordinates in ([(r, i), (r, i + 1), (r + 1, i)],
                                    [(r + 1, i + 2), (r + 1, i + 1), (r, i + 2)]):
                    digits = [rows[a][b] for a, b in coordinates if b < len(rows[a])]
                    if digits:
                        assert len(digits) == 3
                        codes = [digit * 5 ** (2 - k) for k, digit in enumerate(digits)]
                        cells.append((sum(codes), coordinates))
        assert [x for x, _ in cells] == packet["values"]
        physical[name] = cells
    with (ROOT / "data/derived/trigrams.csv").open(newline="") as src:
        tapes = {(row["message"], int(row["index"])): int(row["value"]) for row in csv.DictReader(src)}
    assert tapes == {(m, i): c[0] for m, cells in physical.items() for i, c in enumerate(cells)}
    all_rows = re.findall(r"^\| (P\d{2}) \| ([EW])(\d) \[(\d+),(\d+)\) / ([EW])(\d) \[(\d+),(\d+)\) \|",
                          ATLAS.read_text(), re.M)
    assert len(all_rows) == 18

    def endpoint(panel, ordinal, body):
        x, geometry = physical[keys[panel] + ordinal][body + 1]
        return [panel + ordinal, body, x, [list(point) for point in geometry]]

    catalogues = {0: [], 4: []}
    for r, entry in enumerate(all_rows):
        name, left, k, a, end, right, j, b, stop = entry
        a, b, end, stop = map(int, (a, b, end, stop))
        assert name == f"P{r + 1:02}" and end - a == stop - b
        for trim, table in catalogues.items():
            for i in range(trim, end - a - trim):
                table.append([r, i, endpoint(left, k, a + i), endpoint(right, j, b + i)])
    return catalogues, len(tapes)


def load(name):
    return json.loads((RESULTS / f"{name}.json").read_text())


def literal_cost(row, pool):
    return [i for i, x, y in row if x != y and (x in pool or y in pool)]


def permutations_check(rows, perm, pool, expected):
    assert len(rows) == len(perm) == len(expected)
    for row, p, lost in zip(rows, perm, expected):
        assert len(p) == SIZE and set(p) == set(range(SIZE))
        assert all(p[x] == x for x in pool)
        assert [i for i, x, y in row if p[x] != y] == lost
        assert literal_cost(row, pool) == lost


def check_main(trim, table, rows):
    receipt = load(f"eye_trim{trim}")
    assert receipt["status"] == "COMPLETE"
    for fresh, archived in zip(table, receipt["catalogue"]):
        row, offset, first, second = fresh
        assert archived["row"] == f"P{row + 1:02}" and archived["offset"] == offset
        assert [[p["panel"], p["body"], p["label"], p["eyes"]] for p in archived["cells"]] == [first, second]
    assert len(table) == len(receipt["catalogue"])
    moving = {label for row in rows for _, x, y in row if x != y for label in (x, y)}
    assert sorted(set(range(SIZE)) - moving) == receipt["cases"]["0_free"]["reservoir"]
    for key, case in receipt["cases"].items():
        budget = int(key[0])
        reasons = {}
        for label in range(SIZE):
            rejected = [[r, len(literal_cost(row, {label}))] for r, row in enumerate(rows)
                        if len(literal_cost(row, {label})) > budget]
            if rejected:
                reasons[str(label)] = rejected
        assert reasons == case["excluded_labels"]
        if case["capacity"] is None:
            assert key.endswith("anchor") and str(ANCHOR) in reasons
            continue
        selected = set(case["reservoir"])
        assert len(selected) == case["capacity"]
        assert all(len(offsets) <= budget for offsets in case["discarded_offsets"])
        permutations_check(rows, case["row_permutations"], selected, case["discarded_offsets"])
    maxima = load(f"maxima_trim{trim}")
    for budget, data in maxima["cases"].items():
        listed = data["all"]["reservoirs"]
        cap = receipt["cases"][f"{budget}_free"]["capacity"]
        assert len(set(map(tuple, listed))) == data["all"]["count"]
        for pool in listed:
            assert len(pool) == cap and all(len(literal_cost(row, pool)) <= int(budget) for row in rows)
    return sum(len(x["all"]["reservoirs"]) for x in maxima["cases"].values())


def check_frontier(trim, rows):
    sources = [load(f"frontier_trim{trim}"), load(f"frontier_retry_trim{trim}")]
    if trim == 4:
        sources.extend((load("frontier_finish_trim4"), load("frontier_cover_trim4")))
    total, supports = 0, 0
    directory = set()
    for source in sources:
        for key, case in source["cases"].items():
            assert key not in directory
            directory.add(key)
            budget, mode, need = key.split("_")
            budget, need = int(budget), int(need)
            retained = case["kept"]
            for bits, pool in case["maximizers"].items():
                assert len(set(pool)) == need and (mode != "anchor" or ANCHOR in pool)
                allowed = {i for i, row in enumerate(rows) if len(literal_cost(row, pool)) <= budget}
                assert len(allowed) == retained and sum(1 << i for i in allowed) == int(bits)
                supports += 1
            r = case["representative"]
            subset = [row for i, row in enumerate(rows) if r["retained_row_mask"] & (1 << i)]
            permutations_check(subset, r["permutations"], set(r["pool"]), r["removed_offsets"])
            expected = sum(comb(18, i) for i in range(retained, min(18, retained + 1) + 1))
            if "verified_negative_cores" in case:
                verify_cover(rows, mode, budget, need, retained, case)
                assert case["covered_count"] == expected
            else:
                counts = case["replay_passes_by_level"]
                if isinstance(counts[str(retained)], dict):
                    assert sum(x["positive"] + x["negative"] for x in counts.values()) == expected
                else:
                    assert case["replay"]["tests"] == expected
                    exact = counts[str(retained)]
                    assert (exact[1] if isinstance(exact, list) else exact) == len(case["maximizers"])
            total += 1
        for scope, recorded in source.get("provisional", {}).items():
            if "witness" not in recorded:
                continue
            pool = recorded["witness"]
            mode, need = scope.split("_")
            assert len(set(pool)) == int(need) and (mode != "anchor" or ANCHOR in pool)
            actual = [r for r, row in enumerate(rows) if len(literal_cost(row, pool)) <= 1]
            assert len(actual) == recorded["kept_at_least"]
            assert sum(1 << r for r in actual) == recorded["retained_mask"]
    return {"thresholds": total, "maximizing_supports": supports}


def verify_cover(rows, mode, budget, need, level, case):
    full = (1 << len(rows)) - 1
    negatives = bytearray(full + 1)
    replay = MaskFrontier(rows, SIZE, budget, ANCHOR if mode == "anchor" else None, lambda: None)
    for core in case["verified_negative_cores"]:
        subset = tuple(i for i in range(len(rows)) if core & (1 << i))
        assert replay.solve(subset, need) is None
        rest = full ^ core
        x = rest
        while True:
            negatives[core | x] = 1
            if not x:
                break
            x = (x - 1) & rest
    good = set(map(int, case["maximizers"]))
    for choice in combinations(range(len(rows)), level):
        mask = sum(1 << r for r in choice)
        assert bool(negatives[mask]) != (mask in good)
    for choice in combinations(range(len(rows)), level + 1):
        mask = sum(1 << r for r in choice)
        assert negatives[mask] or any(mask ^ (1 << r) not in good for r in choice)


def check_setwise(trim, rows):
    source = load(f"setwise_trim{trim}")
    audited = {}
    for budget, case in source["cases"].items():
        comp = list(range(SIZE))
        by_offset = [dict((i, (x, y)) for i, x, y in row) for row in rows]
        for r, offset, path in case["proof"]:
            x, y = by_offset[r][offset]
            a, b = comp[x], comp[y]
            assert a != b
            cursor = a
            assert offset not in path and len(set(path)) == len(path)
            for cell in path:
                p, q = (comp[v] for v in by_offset[r][cell])
                assert cursor in (p, q)
                cursor = q if cursor == p else p
            assert budget == "0" or cursor == b
            for i, owner in enumerate(comp):
                if owner in (a, b):
                    comp[i] = min(a, b)
        joined = defaultdict(list)
        for label, owner in enumerate(comp):
            joined[owner].append(label)
        assert list(joined.values()) == case["components"]
        largest = max(joined.values(), key=len)
        record = {"merges": len(case["proof"]), "largest": len(largest),
                  "anchor_component": len(joined[comp[ANCHOR]])}
        if trim == 4 and budget == "1":
            out = {comp[v] for v in largest}
            remaining = set(joined) - out
            assert all(len(joined[i]) == 1 for i in remaining)
            by_pair = {}
            for r, row in enumerate(rows):
                touching = {}
                for i, x, y in row:
                    if comp[x] in out and comp[y] in remaining:
                        touching.setdefault(comp[y], i)
                    elif comp[y] in out and comp[x] in remaining:
                        touching.setdefault(comp[x], i)
                for a, b in combinations(sorted(touching), 2):
                    by_pair.setdefault((a, b), [r, touching[a], touching[b]])
            packets = []
            for v in sorted(remaining, key=lambda x: (-sum(x in pair for pair in by_pair), x)):
                for packet in packets:
                    if all(tuple(sorted((v, w))) in by_pair for w in packet):
                        packet.append(v)
                        break
                else:
                    packets.append([v])
            assert len(packets) < 27
            proofs = [(sorted(packet), [by_pair[p] for p in combinations(sorted(packet), 2)])
                      for packet in packets]
            record.update(clique_upper=len(packets), cliques=proofs)
        audited[budget] = record
    return audited


def check_budgets(trim, table, rows):
    uniform = load(f"minimax_trim{trim}")
    unique = load(f"physical_trim{trim}")
    addresses = sorted({tuple(cell[:2]) for _, _, a, b in table for cell in (a, b)})
    identifiers = {addr: i for i, addr in enumerate(addresses)}
    assert [list(x) for x in addresses] == unique["positions"]
    tokens = unique["labels"]
    physical = defaultdict(list)
    for r, i, a, b in table:
        u, v = identifiers[tuple(a[:2])], identifiers[tuple(b[:2])]
        assert tokens[u] == a[2] and tokens[v] == b[2]
        physical[r].append((i, u, v))
    edges = sorted({tuple(sorted((u, v))) for row in physical.values()
                    for _, u, v in row if tokens[u] != tokens[v]})
    assert [list(e) for e in edges] == unique["physical_edges"]
    for name, case in uniform["cases"].items():
        key = ANCHOR if name.startswith("anchor") else None
        need = int(name.split("_")[1])
        pool = set(case["pool"])
        assert len(pool) == need and (key is None or key in pool)
        assert max(case["row_costs"]) == case["upper"]
        assert list(map(len, case["removed_offsets"])) == case["row_costs"]
        permutations_check(rows, case["permutations"], pool, case["removed_offsets"])
        assert replay_certificate(rows, SIZE, need, key, case["lp_certificate"]) == case["rational_replay"]
    for name, case in unique["cases"].items():
        key = ANCHOR if name.startswith("anchor") else None
        need = int(name.split("_")[1])
        pool = set(case["pool"])
        marked = set(case["physical_indices"])
        assert len(pool) == need and (key is None or key in pool) and len(marked) == case["upper"]
        for r, row in physical.items():
            proof = case["row_replay"][f"P{r + 1:02}"]
            erased = [i for i, u, v in row if u in marked or v in marked]
            p = proof["permutation"]
            assert erased == proof["erased_offsets"] and len(p) == SIZE and set(p) == set(range(SIZE))
            assert all(p[x] == x for x in pool)
            assert all(p[tokens[u]] == tokens[v] for i, u, v in row if u not in marked and v not in marked)
        assert replay_lower(tokens, edges, SIZE, need, key, case["lp_certificate"]) == case["rational_replay"]
    if not trim:
        linear = load("charge_tree_trim0")
        assert audit_tree(rows, SIZE, 30, 9, linear["tree"], Counter()) == linear["status"]
        shared = load("physical_tree_trim0")
        assert replay_tree(tokens, edges, SIZE, 30, ANCHOR, 56, shared["tree"], Counter()) == shared["status"]
    return {"uniform_cases": len(uniform["cases"]), "physical_cases": len(unique["cases"])}


def check_mutation(rows):
    case = load("eye_trim0")["cases"]["1_free"]
    damaged = deepcopy(case["row_permutations"])
    damaged[0][0] = damaged[0][1]
    try:
        permutations_check(rows, damaged, set(case["reservoir"]), case["discarded_offsets"])
    except AssertionError:
        pass
    else:
        raise AssertionError("corrupted completion was accepted")


def main():
    start, begun = time.process_time(), utc()
    catalogues, tokens = source_catalogues()
    out = {"start_utc": begun, "trigrams": tokens, "views": {}}
    for trim, table in catalogues.items():
        rows = [[] for _ in range(18)]
        for row, offset, a, b in table:
            rows[row].append((offset, a[2], b[2]))
        if trim == 0:
            check_mutation(rows)
        out["views"][trim] = {"incidences": len(table), "stationary_maxima": check_main(trim, table, rows),
                             "frontier": check_frontier(trim, rows), "setwise": check_setwise(trim, rows),
                             "threshold_witnesses": check_budgets(trim, table, rows)}
    out.update(end_utc=utc(), cpu_s=time.process_time() - start, corrupt_completion_rejected=True)
    save("archive_audit.json", out)
    print(f"Audited {out['trigrams']} trigrams, 886 atlas incidences and a corrupted witness", flush=True)


if __name__ == "__main__":
    main()
