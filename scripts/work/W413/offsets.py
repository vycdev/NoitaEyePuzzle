"""Close local offset differences and check all-different neighborhoods."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations
import json
from pathlib import Path
from random import Random
from runpy import run_path
from time import perf_counter, process_time

CIRCLE = run_path(str(Path(__file__).with_name("circle.py")))
BULK, NOTE, RESULTS, WIDTHS = (CIRCLE[key] for key in ("BULK", "NOTE", "RESULTS", "WIDTHS"))
carriers, check_freeze, digest, now, save = (CIRCLE[key] for key in ("carriers", "check_freeze", "digest", "now", "save"))
collect_sets, combine_bits, prefix_bits = (CIRCLE[key] for key in ("collect_sets", "combine_bits", "prefix_bits"))
ERASURES = run_path(str(Path(__file__).with_name("erasures.py")))
oriented_offsets, rotated = (ERASURES[key] for key in ("oriented_offsets", "rotated"))
from controls import NATIVE
from feasibility import SIZE, starts, members

CAP = 600


def domains_numeric(bits, width):
    n = len(bits)
    domains = [[0] * n for _ in range(n)]
    for a, b in combinations(range(n), 2):
        overlap, union = bin(bits[a] & bits[b]).count("1"), bin(bits[a] | bits[b]).count("1")
        low = max(1, union - width)
        high = width - overlap if overlap else SIZE // 2
        allowed = sum((1 << d) | (1 << (SIZE - d)) for d in range(low, high + 1))
        domains[a][b] = domains[b][a] = allowed
    return domains


def domains_literal(sets, width):
    n = len(sets)
    domains = [[set() for _ in range(n)] for _ in range(n)]
    for a, b in combinations(range(n), 2):
        overlap, union = len(sets[a] & sets[b]), len(sets[a] | sets[b])
        offsets = set(members(oriented_offsets(SIZE, width, overlap, union))) - {0}
        domains[a][b] = domains[b][a] = offsets
    return domains


@lru_cache(maxsize=131072)
def compose(a, b, size):
    mask = 0
    full = (1 << size) - 1
    for shift in members(a):
        mask |= rotated(b, shift, size)
        if mask == full:
            break
    return mask


@lru_cache(maxsize=131072)
def reflect(mask, size):
    return sum(1 << ((-offset) % size) for offset in members(mask))


def hall_deficit(rows, anchor):
    """Augment one phase at a time and return the reachable deficient phase set."""
    unassigned = sorted((p for p in range(len(rows)) if p != anchor), key=lambda p: (bin(rows[p]).count("1"), p))
    occupiers = {}
    for phase in unassigned:
        reached_phase, reached_offsets = set(), set()

        def move(src):
            reached_phase.add(src)
            for offset in members(rows[src]):
                if offset in reached_offsets:
                    continue
                reached_offsets.add(offset)
                previous = occupiers.get(offset)
                if previous is None or (previous not in reached_phase and move(previous)):
                    occupiers[offset] = src
                    return True
            return False

        if not move(phase):
            return sorted(reached_phase)
    return None


def reduce_domains(domains, size, end):
    n = len(domains)
    pairs = list(combinations(range(n), 2))
    changes = []
    for i, j in pairs:
        if not domains[i][j]:
            return {"status": "excluded", "reason": "empty", "edge": [i, j]}, changes
    passes = 0
    while True:
        passes += 1
        compared = len(changes)
        for k in range(n):
            if process_time() >= end:
                return {"status": "cap", "passes": passes}, changes
            for i, j in pairs:
                if i == k or j == k:
                    continue
                allowed = domains[i][j]
                a, b = domains[i][k], domains[k][j]
                x, y = sorted((a, b))
                reduced = allowed & compose(x, y, size)
                if reduced == allowed:
                    continue
                domains[i][j], domains[j][i] = reduced, reflect(reduced, size)
                changes.append((i, j, k, reduced))
                if not reduced:
                    return {"status": "excluded", "reason": "empty", "edge": [i, j], "passes": passes}, changes
        if compared == len(changes):
            break
    for anchor, row in enumerate(domains):
        deficit = hall_deficit(row, anchor)
        if deficit:
            return {"status": "excluded", "reason": "hall", "anchor": anchor, "deficit": deficit,
                    "passes": passes}, changes
    return {"status": "survives", "passes": passes,
            "minimum_pair_domain": min(bin(domains[a][b]).count("1") for a, b in pairs)}, changes


def audit_changes(domains, outcome, changes, size, end, compare=None):
    for i, j, k, claimed in changes:
        if process_time() >= end:
            return False
        computed = domains[i][j] & {(a + b) % size for a in domains[i][k] for b in domains[k][j]}
        assert computed == set(members(claimed))
        domains[i][j], domains[j][i] = computed, {(-x) % size for x in computed}
    if compare is not None:
        assert domains == [[set(members(x)) for x in row] for row in compare]
    if outcome["status"] == "excluded":
        if outcome["reason"] == "empty":
            i, j = outcome["edge"]
            assert not domains[i][j]
        else:
            anchor, affected = outcome["anchor"], outcome["deficit"]
            assert affected and anchor not in affected and len(set(affected)) == len(affected)
            used = set.union(*(domains[anchor][p] for p in affected))
            assert len(used) < len(affected)
            outcome["hall_offset_count"] = len(used)
    return True


def tiny(total_end):
    rng = Random("W413|offsets|tiny")
    record = Counter()
    for size, n in ((5, 3), (7, 4), (9, 5)):
        for t in range(32):
            true = rng.sample(range(size), n) if t % 2 else None
            domains = [[0] * n for _ in range(n)]
            literal = [[set() for _ in range(n)] for _ in range(n)]
            for a, b in combinations(range(n), 2):
                allowed = {i for i in range(1, size) if rng.getrandbits(1)}
                if true:
                    allowed.add((true[b] - true[a]) % size)
                reverse = {(-v) % size for v in allowed}
                literal[a][b], literal[b][a] = allowed, reverse
                domains[a][b], domains[b][a] = (sum(1 << d for d in col) for col in (allowed, reverse))
            exact = any(all((assignment[b] - assignment[a]) % size in literal[a][b]
                            for a, b in combinations(range(n), 2))
                        for tail in permutations(range(1, size), n - 1) for assignment in [(0, *tail)])
            status, changes = reduce_domains(domains, size, total_end)
            assert audit_changes(literal, status, changes, size, total_end, domains)
            assert not exact or status["status"] == "survives"
            record["exact_yes" if exact else "exact_no"] += 1
            record[status["status"]] += 1
            record["edits_replayed"] += len(changes)
    assert record["excluded"] and record["survives"] and record["exact_yes"] and record["exact_no"]
    return record


def screen(bits, sets, width, end):
    assert bits == [sum(1 << g for g in col) for col in sets]
    numeric, literal = domains_numeric(bits, width), domains_literal(sets, width)
    assert numeric == [[sum(1 << x for x in cell) for cell in row] for row in literal]
    status, updates = reduce_domains(numeric, SIZE, end[0])
    if not audit_changes(literal, status, updates, SIZE, end[1], numeric):
        status = {"status": "replay_cap"}
    status["updates"] = len(updates)
    return status, updates


def main():
    before, initial_cpu = perf_counter(), process_time()
    check_freeze()
    prior = json.loads((RESULTS / "controls.json").read_text())
    path = BULK / "controls.json"
    assert prior["qualified"] and digest(path) == prior["generated_sha256"]
    fixed = NOTE.read_text().split("### Follow-up I", 1)[1].split("\n## ", 1)[0].strip()
    save(RESULTS / "offsets_freeze.json", {"utc": now(), "protocol": "### Follow-up I" + fixed,
         "script_sha256": digest(Path(__file__)), "primary_freeze_sha256": digest(RESULTS / "freeze.json"),
         "controls_sha256": digest(path), "cpu_cap": CAP,
         "reuse": {name: digest(Path(__file__).with_name(name)) for name in ("circle.py", "erasures.py")}})
    ends = initial_cpu + CAP, initial_cpu + 2 * CAP
    oracle = tiny(ends[0])
    controls, proofs = [], {"controls": [], "eye": []}
    for case in json.loads(path.read_text()):
        assert case["status"] == "complete"
        width = NATIVE[case["language"]]
        phases = starts(case["true_mask"], 6)
        for arm, wire in case["wires"].items():
            data = wire[:6]
            status, updates = screen(combine_bits(prefix_bits(data), phases), collect_sets(data, phases), width, ends)
            controls.append(dict(language=case["language"], index=case["index"], arm=arm, width=width, **status))
            proofs["controls"].append(updates)
    qualified = all(sum(r["arm"] == a and r["status"] == "survives" for r in controls) == 8
                    for a in ("nearest", "dual"))
    raw, csv, _ = carriers()
    bits = prefix_bits(raw[:6])
    scopes = []
    for width in WIDTHS:
        for mask in range(0, 256, 8):
            phases = starts(mask, 6)
            direct = [17 * int(bit) for bit in f"0{mask:08b}"[:6]]
            status, updates = screen(combine_bits(bits, phases), collect_sets(csv[:6], direct), width, ends)
            scopes.append(dict(mask=mask, width=width, **status))
            proofs["eye"].append(updates)
    proof = BULK / "offset_propagation.json"
    save(proof, proofs)
    summary = {w: Counter(row["status"] for row in scopes if row["width"] == w) for w in WIDTHS}
    out = {"qualified": qualified, "controls": controls, "eyes": scopes, "summary": summary, "tiny": oracle,
           "cpu_seconds": process_time() - initial_cpu, "wall_seconds": perf_counter() - before,
           "bulk_proof": {"size": proof.stat().st_size, "sha256": digest(proof)}}
    save(RESULTS / "offsets.json", out)
    print(summary, flush=True)
    print({"qualified": qualified, "control": {arm: Counter(r["status"] for r in controls if r["arm"] == arm)
                                               for arm in ("paired", "nearest", "dual", "euler")}}, flush=True)


if __name__ == "__main__":
    main()
