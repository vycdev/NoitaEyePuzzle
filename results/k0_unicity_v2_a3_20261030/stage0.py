"""Step402: exhaustive fork-control audit; no Eye symbols or later-stage fit.

Run with the owner's absolute venv interpreter; output must be a new directory.
Only the exact published-framing receipt from step388 is read as scientific data.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import itertools as it
import json
import math
import os
from pathlib import Path
import random
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / "results/k0_unicity_distance_20261030"
START = dt.datetime.fromisoformat("2026-10-30T02:05:59+00:00")


def write(path, value):
    with path.open("x") as f:
        json.dump(value, f, indent=2)
        f.write("\n")


def lcp(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


def parity(p):
    return sum(p[i] > p[j] for i in range(len(p)) for j in range(i + 1, len(p))) % 2


def encode(text, actions, n):
    # A physical site -> face deck; read, then compose D <- D U_a.
    deck = list(range(n))
    out = []
    for a in text:
        out.append(deck[a])
        deck = [deck[actions[a][i]] for i in range(n)]
    return out


def decode(cipher, actions, n):
    # Independent face -> site location representation and inverse action.
    inverse = []
    for action in actions:
        inv = [0] * n
        for i, j in enumerate(action):
            inv[j] = i
        inverse.append(inv)
    locations = list(range(n))
    out = []
    for c in cipher:
        a = locations[c]
        if a >= len(actions):
            return None
        out.append(a)
        locations = [inverse[a][i] for i in locations]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=Path)
    args = ap.parse_args()
    out = args.out.resolve()
    assert out.is_relative_to(HERE / "generated"), "all outputs must be task-local generated"
    out.mkdir(parents=True, exist_ok=False)
    anchor = time.monotonic()
    initial_charge = (dt.datetime.now(dt.timezone.utc) - START).total_seconds()

    def checkpoint(stage):
        utc = dt.datetime.now(dt.timezone.utc)
        charged = max((utc - START).total_seconds(), initial_charge + time.monotonic() - anchor)
        row = dict(stage=stage, utc=utc.isoformat(), charged_seconds=charged,
                   remaining_seconds=14400 - charged)
        with (out / "CLOCK.jsonl").open("a") as f:
            f.write(json.dumps(row) + "\n")
        assert charged < 14400, "overall deadline"
        return row

    stage_start = checkpoint("before Stage0 exhaustive framing precheck")
    inputs = json.loads((OLD / "SCIENTIFIC_INPUTS.json").read_text())["published_framing"]
    old_frame = json.loads((OLD / "FRAMING_CONTROL.json").read_text())
    lengths = [(x + 3) // 4 for x in inputs["lengths"]]
    expected = [(x + 3) // 4 for x in inputs["pairwise_opening_lengths_upper_triangle"]]
    forks = [{"depth": (f["fork_offset"] + 3) // 4,
              "published_depth": f["fork_offset"],
              "groups": [[i - 1 for i in g] for g in f["children_bodies_1based"]]}
             for f in old_frame["nodes"]]
    arities = [len(f["groups"]) for f in forks]
    assert arities == [2, 3, 2, 3, 3]
    offsets = [0]
    for a in arities:
        offsets.append(offsets[-1] + a)

    def packet(assignment, rng=None):
        bodies = [[] for _ in lengths]
        for t in range(max(lengths)):
            active = [i for i, size in enumerate(lengths) if t < size]
            # Edges are shared iff their parents have not yet diverged.
            groups = {}
            for i in active:
                groups.setdefault(tuple(bodies[i]), []).append(i)
            for group in groups.values():
                for i in group:
                    bodies[i].append(0 if rng is None else None)
                if rng is not None:
                    a = rng.randrange(3)
                    for i in group:
                        bodies[i][-1] = a
            for f, start, end in zip(forks, offsets, offsets[1:]):
                if t == f["depth"]:
                    for group, a in zip(f["groups"], assignment[start:end]):
                        for i in group:
                            bodies[i][-1] = a
        return bodies

    def check_tree(bodies, target=expected):
        observed = [lcp(bodies[i], bodies[j]) for i in range(9) for j in range(i + 1, 9)]
        assert observed == target, (observed, target)

    assignments = {}
    census = []
    for alphabet in (2, 3):
        legal = []
        checked = 0
        local = []
        for arity in arities:
            words = list(it.product(range(alphabet), repeat=arity))
            local.append(dict(arity=arity, checked=len(words),
                              legal=sum(len(set(w)) == arity for w in words)))
        for values in it.product(range(alphabet), repeat=offsets[-1]):
            checked += 1
            if all(len(set(values[s:e])) == e - s for s, e in zip(offsets, offsets[1:])):
                legal.append(values)
        independent = math.prod(math.perm(alphabet, k) if k <= alphabet else 0 for k in arities)
        assert len(legal) == independent
        assignments[alphabet] = legal
        census.append(dict(A=alphabet, global_assignments_checked=checked,
                           global_assignments_legal=len(legal), independent_product=independent,
                           per_fork=local))
    assert len(assignments[3]) == 7776 and not assignments[2]
    checkpoint("Stage0 exhaustive assignment census complete")

    cells = []
    plant_hashes = []
    for n in (4, 5):
        # Even actions have an exact TC4 and TC8 factorization with S=id:
        # distance <=4, then pad by identical transposition pairs.
        legal_actions = []
        for a in range(3):
            legal_actions.append([p for p in it.permutations(range(n))
                                  if parity(p) == 0 and all(p[b] != a for b in range(3))])
        actions = [p[0] for p in legal_actions]
        all_ticks = 0
        for assignment in assignments[3]:
            plain = packet(assignment)
            check_tree(plain)
            cipher = [encode(body, actions, n) for body in plain]
            check_tree(cipher)
            assert all(all(x != y for x, y in zip(body, body[1:])) for body in cipher)
            assert [decode(body, actions, n) for body in cipher] == plain
            all_ticks += sum(map(len, plain))
        seed = 402000000 + n
        rng = random.Random(seed)
        for trial in range(32):
            assignment = rng.choice(assignments[3])
            key = [rng.choice(p) for p in legal_actions]
            plain = packet(assignment, rng)
            cipher = [encode(body, key, n) for body in plain]
            check_tree(plain)
            check_tree(cipher)
            assert [decode(body, key, n) for body in cipher] == plain
            assert all(all(x != y for x, y in zip(body, body[1:])) for body in cipher)
            blob = json.dumps(dict(n=n, actions=key, plain=plain, cipher=cipher), separators=(",", ":")).encode()
            plant_hashes.append(dict(N=n, trial=trial, sha256=hashlib.sha256(blob).hexdigest()))
        cells.append(dict(N=n, A=3, status="PASS", even_actions_per_letter=[len(p) for p in legal_actions],
                          witness_actions=actions, assignments_physically_checked=7776,
                          independent_inverse_replays=7776 * 9 + 32 * 9,
                          exhaustive_characters=all_ticks, fresh_random_plants=32, seed=seed))
        checkpoint(f"Stage0 N{n}/A3 physical framing verified")

    # Construct and independently validate the smallest leaf-preserving A2 repair.
    canonical = assignments[3][0]
    original = packet(canonical)
    repaired = [[] for _ in lengths]
    for i, body in enumerate(original):
        for t, a in enumerate(body):
            f = next((f for f in forks if f["depth"] == t and any(i in g for g in f["groups"])), None)
            if f is None:
                repaired[i].append(0)
            else:
                child = next(j for j, group in enumerate(f["groups"]) if i in group)
                repaired[i].extend(([0], [1, 0], [1, 1])[child] if len(f["groups"]) == 3 else [child])
    repaired_lcp = [lcp(repaired[i], repaired[j]) for i in range(9) for j in range(i + 1, 9)]
    # Every actual prefix node of the changed tree has at most two children.
    children = {}
    for body in repaired:
        for t, a in enumerate(body):
            children.setdefault(tuple(body[:t]), set()).add(a)
    assert max(map(len, children.values())) == 2
    assert len({tuple(body[:t]) for body in repaired for t in range(1, len(body) + 1)}) == 234

    result = dict(
        status="FAILED_CONTROL", A3_framing_status="PASS", A2_negative_status="PASS",
        full_required_grid_framing_status="FAIL",
        reason="32 framed plants per cell is impossible for the mandatory A2 cells on this unchanged tree. The expected A2 negative has no legal plant; explicitly exempting A2 from positive framed controls would be a new protocol.",
        minimum_A=3, fork_depths=[f["depth"] for f in forks], forks=forks,
        published_lengths=inputs["lengths"], scaled_lengths=lengths,
        scaled_total=sum(lengths), scaled_lcp_upper_triangle=expected,
        scaled_unique_trie_edges=231, census=census, physical_A3_cells=cells,
        A2_cells=[dict(N=n, A=2, legal_fork_assignments=0, framed_support=0,
                      required_plants=32, possible_plants=0) for n in (4, 5)],
        optional_N6_A2=dict(status="NOT MEASURED", framed_support_if_required=0,
                           reason="Stage0 stop occurs before the Stage1 1%-key forecast"),
        minimal_binary_repair=dict(extra_branching_vertices=3,
            lower_bound="Each of three distinct ternary vertices needs at least one extra binary branching vertex; a three-leaf binary tree has two branching vertices.",
            construction="Replace each ternary child edge by prefix code 0,10,11; retain both children at existing binary forks.",
            changed_lengths=list(map(len, repaired)), changed_total=sum(map(len, repaired)),
            changed_lcp_upper_triangle=repaired_lcp, unique_trie_edges=234,
            maximum_fork_arity=2, authorized_as_substitute=False),
        later_stages_run=False, readable_text_sought=False, eye_symbols_accessed=False,
    )
    end = checkpoint("Stage0 FAILED_CONTROL full grid; later stages prohibited")
    assert end["charged_seconds"] < 1200, "Stage0 cap from run start"
    result["checkpoint"] = end
    result["stage0_compute_seconds"] = time.monotonic() - anchor
    write(out / "FRAMING_CONTROL.json", result)
    write(out / "PLANT_HASHES.json", plant_hashes)
    curve = json.loads((OLD / "CURVES_N5.json").read_text())
    write(out / "REUSED_N5_A2.json", dict(
        source="results/k0_unicity_distance_20261030/CURVES_N5.json",
        sha256=hashlib.sha256((OLD / "CURVES_N5.json").read_bytes()).hexdigest(),
        K_eff=51600, key_bits=math.log2(51600), L_fit=15,
        first_fraction_below_001=24, reused_without_regrading=True,
        rational_curve_entries=len(curve["curves"])))
    print(json.dumps(dict(status=result["status"], A3="PASS", A2="zero assignments as expected",
                          full_grid="FAIL: mandatory A2 plants impossible", checkpoint=end)))


if __name__ == "__main__":
    main()
