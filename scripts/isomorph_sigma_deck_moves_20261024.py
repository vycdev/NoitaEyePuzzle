"""Bounded structural deck-action audit. Never fits an Eye key or plaintext.

Each mode runs in a child with a process timeout and the owner's absolute UTC
deadline. Input paths are exact; no recursive input discovery or old imports.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/isomorph_sigma_deck_moves_20261024"
FRESH = ROOT / "results/fresh_eyes_20261024"
SOURCE = Path(r"C:\Users\Vycto\AppData\Local\Temp\claude\C--Users-Vycto-Documents-GitHub-NoitaEyePuzzle\ffa207f0-e644-43d3-be6c-1072bef7e2cf\scratchpad\fresh_eyes")
DEADLINE = datetime(2026, 10, 24, 14, 21, 57, tzinfo=timezone.utc)
FILES = ["FRESH_REPORT.md", "aligned_isomorphs.json", "permutation_commutation.json",
         "analysis_common.mjs", "constraint_diagnostics.mjs", "test_constraints.mjs",
         "input_hashes.json"]
STRONG = [
    ("A", "east4", 68, "west4", 71, 34),
    ("B", "west4", 34, "east5", 33, 33),
    ("C", "west4", 68, "east5", 66, 33),
    ("D", "west1", 29, "east2", 34, 28),
    ("E", "east4", 68, "east5", 69, 30),
]
START_MONO = time.monotonic()
LOCAL_SECONDS = 60


def guard():
    if time.monotonic() - START_MONO > LOCAL_SECONDS:
        raise TimeoutError("local computation budget expired")
    if datetime.now(timezone.utc) >= DEADLINE:
        raise TimeoutError("owner's absolute UTC deadline expired")


def digest(path):
    b = path.read_bytes()
    return {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}


def put(path, obj):
    guard()
    data = json.dumps(obj, indent=2, sort_keys=True) + "\n"
    if path.exists():
        if path.read_text(encoding="utf-8") != data:
            raise ValueError(f"refusing to replace a differing receipt: {path}")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding="utf-8", newline="\n")


def get(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def comp(p, q):
    return tuple(p[q[x]] for x in range(len(p)))


def inv(p):
    q = [0] * len(p)
    for x, y in enumerate(p):
        q[y] = x
    return tuple(q)


def identity(n):
    return tuple(range(n))


def swap(n, a, b):
    p = list(range(n))
    p[a], p[b] = p[b], p[a]
    return tuple(p)


def cut(n, q):
    return tuple((x + q) % n for x in range(n))


def cycles(p):
    seen, out = set(), []
    for x in range(len(p)):
        if x not in seen:
            c, y = [], x
            while y not in seen:
                seen.add(y)
                c.append(y)
                y = p[y]
            out.append(c)
    return out


def parity(p):
    return (len(p) - len(cycles(p))) % 2


def complete(m, n, desired=None):
    """Close each directed path separately: minimum transposition extension."""
    assert len(set(m.values())) == len(m)
    p = list(range(n))
    for a, b in m.items():
        p[a] = b
    incoming = set(m.values())
    for a in set(m) - incoming:
        b = a
        while b in m:
            b = m[b]
        p[b] = a
    assert sorted(p) == list(range(n))
    if desired is not None and parity(p) != desired:
        free = sorted(set(range(n)) - set(m))
        assert len(free) >= 2
        p[free[0]], p[free[1]] = p[free[1]], p[free[0]]
    assert all(p[a] == b for a, b in m.items())
    return tuple(p)


def min_swaps(m, n):
    return n - len(cycles(complete(m, n)))


def near_cycle(m, n):
    """Complete m, then exhibit its distance to a full n-cycle.

    Merge open path components at unconstrained outgoing edges first. The
    remaining closed prescribed cycles each cost one swap to join the main
    cycle. This constructs a witness, not a recovered physical cyclic order.
    """
    p = complete(m, n)
    open_reps = [next(x for x in c if x not in m) for c in cycles(p)
                 if any(x not in m for x in c)]
    if open_reps:
        for x in open_reps[1:]:
            p = comp(p, swap(n, open_reps[0], x))
    assert all(p[x] == y for x, y in m.items())
    cs = cycles(p)
    c = p
    for group in cs[1:]:
        c = comp(c, swap(n, cs[0][0], group[0]))
    assert len(cycles(c)) == 1
    defect = comp(p, inv(c))
    assert len(factor_transpositions(defect)) == len(cs)-1
    return p, c, defect


def factor_transpositions(p):
    # p = T_1 ... T_r under the declared composition convention.
    factors = []
    for c in cycles(p):
        factors.extend(swap(len(p), c[0], x) for x in reversed(c[1:]))
    q = identity(len(p))
    for t in factors:
        q = comp(q, t)
    assert q == p
    return factors


def partial(seq1, seq2):
    assert len(seq1) == len(seq2)
    m, r = {}, {}
    for a, b in zip(seq1, seq2):
        assert a not in m or m[a] == b
        assert b not in r or r[b] == a
        m[a], r[b] = b, a
    return m


def pcompose(m, q):
    return {x: m[y] for x, y in q.items() if y in m}


def pinverse(m):
    return {y: x for x, y in m.items()}


def lcp(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


def ingest():
    FRESH.mkdir(parents=True, exist_ok=True)
    records = []
    for name in FILES:
        guard()
        source, dest = SOURCE / name, FRESH / name
        if dest.exists():
            assert digest(source) == digest(dest)
        else:
            shutil.copyfile(source, dest)
        records.append({"source": str(source), "copy": dest.relative_to(ROOT).as_posix(), **digest(dest)})
    # Preserve the exact owner-supplied bulk input ignored, with a compact value
    # projection as the only executable target input in all later modes.
    raw_source = SOURCE / "messages.json"
    raw_dest = FRESH / "generated/messages.json"
    raw_dest.parent.mkdir(parents=True, exist_ok=True)
    ignore = FRESH / ".gitignore"
    if not ignore.exists():
        ignore.write_text("generated/\n", encoding="utf-8", newline="\n")
    if not raw_dest.exists():
        shutil.copyfile(raw_source, raw_dest)
    assert digest(raw_source) == digest(raw_dest)
    data = get(raw_dest)
    vals = {k: v["values"] for k, v in data["messages"].items()}
    assert sum(map(len, vals.values())) == 1036
    assert len(vals) == 9 and all(set(v) <= set(range(83)) for v in vals.values())
    put(FRESH / "VALUES.json", {"source_sha256": digest(raw_source)["sha256"], "indexing": "zero-based original c indices including c0", "messages": vals})
    records.append({"source": str(raw_source), "copy": raw_dest.relative_to(ROOT).as_posix(), "ignored": True, **digest(raw_dest)})
    records.append({"copy": "results/fresh_eyes_20261024/VALUES.json", **digest(FRESH / "VALUES.json")})
    put(FRESH / "MANIFEST.json", {"artifacts": records, "regenerate": "python scripts/isomorph_sigma_deck_moves_20261024.py ingest --timeout 30", "execution": "Copied upstream scripts are provenance only; none is executed/imported."})
    print(json.dumps({"mode": "ingest", "files": len(records), "values": 1036}))


def packet():
    return get(FRESH / "VALUES.json")["messages"]


class Union:
    def __init__(self, xs):
        self.p = {x: x for x in xs}

    def find(self, x):
        if self.p[x] != x:
            self.p[x] = self.find(self.p[x])
        return self.p[x]

    def join(self, x, y):
        self.p[self.find(x)] = self.find(y)


def synthetic_plaintext(seed, alphabet):
    """Geometry uses lengths and common prefixes only, not target label maps.

    Plant identical suffix action words at the four strong passage offsets.
    Entry actions remain free. Retain the complete pairwise opening geometry.
    """
    vals = packet()
    positions = [(k, t) for k, v in vals.items() for t in range(1, len(v))]
    uf = Union(positions)
    forbidden = []
    names = list(vals)
    for a, b in itertools.combinations(names, 2):
        ll = lcp(vals[a][1:], vals[b][1:])
        for t in range(1, ll + 1):
            uf.join((a, t), (b, t))
        if ll + 1 < min(len(vals[a]), len(vals[b])):
            forbidden.append(((a, ll + 1), (b, ll + 1)))
    for _, a, i, b, j, length in STRONG:
        for d in range(1, length):
            uf.join((a, i + d), (b, j + d))
    edges = {}
    for x, y in forbidden:
        x, y = uf.find(x), uf.find(y)
        assert x != y
        edges.setdefault(x, set()).add(y)
        edges.setdefault(y, set()).add(x)
    rng = random.Random(seed)
    roots = sorted({uf.find(x) for x in positions})
    colors = {}
    for x in sorted(roots, key=lambda x: (-len(edges.get(x, [])), x)):
        used = {colors[y] for y in edges.get(x, []) if y in colors}
        choices = [v for v in range(alphabet) if v not in used]
        assert choices
        colors[x] = rng.choice(choices)
    texts = {k: [colors[uf.find((k, t))] for t in range(1, len(v))] for k, v in vals.items()}
    for a, b in itertools.combinations(names, 2):
        assert lcp(texts[a], texts[b]) == lcp(vals[a][1:], vals[b][1:])
    return texts


def simulate(texts, bank, deck):
    outputs, states = {}, {}
    n = len(deck)
    sites = [f[0] for f in bank]
    assert len(sites) == len(set(sites)) and 0 not in sites
    for name, text in texts.items():
        d, out, trace = deck, [None], [deck]
        for a in text:
            guard()
            previous = d[0]
            d = comp(d, bank[a])
            out.append(d[0])
            assert previous != d[0]
            trace.append(d)
        outputs[name], states[name] = out, trace
        # Supplied-key inverse, with no recovery or gate claim.
        d, recovered = deck, []
        for c in out[1:]:
            a = sites.index(inv(d)[c])
            recovered.append(a)
            d = comp(d, bank[a])
        assert recovered == text
    return outputs, states


def random_cut_swap_bank(rng, n, a, m):
    # F_a = T_1 ... T_m C^q; adjust one swap to make the read sites
    # distinct and nonzero. Actions use <= one cut + m swaps.
    bank = []
    for site in rng.sample(range(1, n), a):
        q = rng.randrange(n)
        p = cut(n, q)
        for _ in range(m - 1):
            x, y = rng.sample(range(n), 2)
            p = comp(swap(n, x, y), p)
        p = comp(swap(n, p[0], site), p)
        assert p[0] == site
        bank.append(p)
    return bank


def conjugate_bank(rng, n, a):
    for _ in range(1000):
        h = tuple(rng.sample(range(n), n))
        by_site = {}
        for q in range(n):
            f = comp(cut(n, -q), comp(h, cut(n, q)))
            if f[0] != 0:
                by_site.setdefault(f[0], (q, f))
        if len(by_site) >= a:
            selected = rng.sample(list(by_site.values()), a)
            return h, [q for q, _ in selected], [f for _, f in selected]
    raise ValueError("failed to construct a supplied-key conjugate bank")


def pure_bank(n, a, m):
    # Disjoint branches from slot 0, each a cycle of length <=m+1.
    assert a < n
    extra = iter(range(a + 1, n))
    bank, edges = [], []
    for label in range(a):
        branch = [0, label + 1]
        for _ in range(m - 1):
            try:
                branch.append(next(extra))
            except StopIteration:
                break
        p = identity(n)
        for x, y in zip(branch, branch[1:]):
            p = comp(p, swap(n, x, y))
            edges.append((x, y))
        assert p[0] == label + 1
        bank.append(p)
    return bank, edges


def orbit(bank, start=0):
    reached, todo = {start}, [start]
    while todo:
        guard()
        x = todo.pop()
        for f in bank:
            y = f[x]
            if y not in reached:
                reached.add(y)
                todo.append(y)
    return reached


def controls():
    rng = random.Random(2026102411)
    # Exhaustive tiny partial-injection completion against every full permutation.
    checked = 0
    for n in range(2, 6):
        all_p = list(itertools.permutations(range(n)))
        for size in range(n + 1):
            for dom in itertools.combinations(range(n), size):
                for images in itertools.permutations(range(n), size):
                    guard()
                    m = dict(zip(dom, images))
                    valid = [p for p in all_p if all(p[x] == y for x, y in m.items())]
                    assert min_swaps(m, n) == min(n - len(cycles(p)) for p in valid)
                    for desired in (0, 1):
                        if n - size >= 2:
                            assert parity(complete(m, n, desired)) == desired
                    assert len(factor_transpositions(complete(m, n))) == min_swaps(m, n)
                    checked += 1
    tiny_banks = 0
    for n in range(3, 7):
        ts = [swap(n, x, y) for x in range(n) for y in range(x + 1, n)]
        for t1 in ts:
            for t2 in ts:
                for t3 in ts:
                    bank = [comp(t1, t2), t3]
                    assert len(orbit(bank)) <= min(n, 4)
                    tiny_banks += 1
    summaries = []
    for family in ("cut_one_swap", "cut_two_swaps", "pure_three_swaps_FI30", "cut_conjugate_shuffle"):
        a = 30 if family == "pure_three_swaps_FI30" else 27
        for case in range(4):
            guard()
            if family == "pure_three_swaps_FI30":
                bank, edges = pure_bank(83, a, 3)
                assert len(orbit(bank)) == 83
                assert len(edges) == 82
            elif family == "cut_conjugate_shuffle":
                h, cuts, bank = conjugate_bank(rng, 83, a)
                assert len(set(parity(f) for f in bank)) == 1
                assert all(parity(f) == parity(h) for f in bank)
            else:
                bank = random_cut_swap_bank(rng, 83, a, 1 if family == "cut_one_swap" else 2)
            text = synthetic_plaintext(2026102400 + case, a)
            deck = tuple(rng.sample(range(83), 83))
            outputs, traces = simulate(text, bank, deck)
            common_checks = 0
            for name, x, i, y, j, length in STRONG:
                sigma = comp(traces[y][j], inv(traces[x][i]))
                for d in range(length):
                    assert outputs[y][j+d] == sigma[outputs[x][i+d]]
                    assert comp(traces[y][j+d], inv(traces[x][i+d])) == sigma
                    common_checks += 1
                # Same-parity actions predict discrepancy sign by start offset.
                if family == "cut_conjugate_shuffle":
                    assert parity(sigma) == (parity(h) * (j - i)) % 2
            summaries.append({"family": family, "case": case, "alphabet": a,
                              "messages": 9, "events": 1027, "roundtrips": 9,
                              "passage_checks": common_checks,
                              "visited_labels": len(set(c for v in outputs.values() for c in v[1:])),
                              "all_geometry": "complete pairwise opening lengths plus five planted suffix-action alignments"})
    # Pure-bank tight examples and cut-conjugate read-site bound.
    pure_checks = 0
    for n in range(3, 20):
        for a in range(1, n):
            for m in range(1, 4):
                b, e = pure_bank(n, a, m)
                assert len(orbit(b)) == min(n, 1 + a*m)
                pure_checks += 1
    capacity_checks = 0
    for n in range(3, 18):
        for m in range(4):
            for _ in range(25):
                h = cut(n, rng.randrange(n))
                for _ in range(m):
                    x, y = rng.sample(range(n), 2)
                    h = comp(swap(n, x, y), h)
                sites = {(h[q]-q) % n for q in range(n)}
                assert len(sites) <= 1+2*m
                capacity_checks += 1
    put(OUT / "CONTROLS.json", {"seed": 2026102411,
        "tiny_completion_oracles": checked, "tiny_two_action_banks": tiny_banks,
        "tight_pure_orbit_cases": pure_checks, "cut_conjugate_capacity_cases": capacity_checks,
        "synthetic_packets": summaries, "status": "PASS",
        "limits": "Supplied keys, fully public seeds; no blinding, recovery or original-key gate credit. Synthetic packets preserve geometry, not target sigma values."})
    print(json.dumps({"mode": "controls", "status": "PASS", "packets": len(summaries), "completion_oracles": checked}))


def map_record(name, a, i, b, j, length, vals):
    aa, bb = vals[a][i:i+length], vals[b][j:j+length]
    m = partial(aa, bb)
    moved = set(x for x, y in m.items() if x != y) | set(y for x, y in m.items() if x != y)
    previous = (vals[a][i-1], vals[b][j-1])
    expanded = list(zip([previous[0]] + aa, [previous[1]] + bb))
    conflicts = []
    for u, v in itertools.combinations(range(len(expanded)), 2):
        x, y = expanded[u], expanded[v]
        if (x[0] == y[0]) != (x[1] == y[1]):
            conflicts.append({"augmented_columns": [u-1, v-1], "pairs": [x, y]})
    base = lcp(vals[a][1:], vals[b][1:])
    return {"id": name, "a": a, "i": i, "b": b, "j": j, "length": length,
            "offset": j-i, "distinct": len(m), "extra_occurrences": length-len(m),
            "literal_equalities": sum(x == y for x, y in zip(aa, bb)),
            "edges": sorted(m.items()), "moved_support_floor": len(moved),
            "min_transpositions_completion": min_swaps(m, 83),
            "both_parities_extend": len(set(range(83))-set(m)) >= 2,
            "full_entry_action_anchor": {"previous": previous, "conflicts": conflicts, "compatible": not conflicts},
            "common_postmarker_prefix": base,
            "branch_action_counts_through_anchor": [i-base, j-base],
            "suffix_actions_assumed": length-1}


def network():
    assert get(OUT / "CONTROLS.json")["status"] == "PASS"
    vals = packet()
    records = [map_record(*spec, vals) for spec in STRONG]
    maps = {r["id"]: dict(r["edges"]) for r in records}
    commutations = []
    for u, v in itertools.combinations("ABCD", 2):
        uv, vu = pcompose(maps[u], maps[v]), pcompose(maps[v], maps[u])
        common = sorted(set(uv) & set(vu))
        commutations.append({"maps": [u, v], "checks": [{"label": x, "uv": uv[x], "vu": vu[x], "agree": uv[x] == vu[x]} for x in common]})
    fresh = get(FRESH / "permutation_commutation.json")
    assert sum(len(c["checks"]) for c in commutations) == fresh["checks"] == 5
    assert sum(not c["agree"] for r in commutations for c in r["checks"]) == fresh["contradictions"] == 5
    # Only A,C,E share the same clock shifts: +3, -2, +1.
    triangles = []
    for u, v, direct in (("A", "C", "E"), ("E", "c", "A"), ("a", "E", "C")):
        extended = {**maps, **{k.lower(): pinverse(m) for k, m in maps.items()}}
        composition = pcompose(extended[v], extended[u])
        d = extended[direct]
        overlap = sorted(set(composition) & set(d))
        triangles.append({"path": [u, v], "direct": direct,
                          "comparisons": [{"label": x, "composed": composition[x], "direct": d[x], "agree": composition[x] == d[x]} for x in overlap],
                          "path_only_edges": sorted((x, y) for x, y in composition.items() if x not in d)})
    assert all(c["agree"] for t in triangles for c in t["comparisons"])
    # Build a simultaneous full-permutation extension of the only legitimate
    # triangle. X=E4->W4; Y=E4->E5; C=Y X^-1. C edges link Y(X^-1(w)).
    # Extend X only after propagating known E and C arrows in both directions.
    x, y, z = dict(maps["A"]), dict(maps["E"]), dict(maps["C"])
    for _ in range(83):
        changed = False
        for w, e in z.items():
            ix, iy = pinverse(x), pinverse(y)
            if w in ix and ix[w] not in y:
                y[ix[w]] = e
                changed = True
            if e in iy and iy[e] not in x:
                x[iy[e]] = w
                changed = True
        if not changed:
            break
    assert len(set(x.values())) == len(x) and len(set(y.values())) == len(y)
    # For still unpaired C arrows, choose an unused abstract E4 source label.
    for w, e in z.items():
        ix, iy = pinverse(x), pinverse(y)
        if w not in ix and e not in iy:
            free = next(v for v in range(83) if v not in x and v not in y)
            x[free], y[free] = w, e
        else:
            assert ix.get(w) == iy.get(e)
    xf, yf = complete(x, 83), complete(y, 83)
    cf = comp(yf, inv(xf))
    assert all(cf[w] == e for w, e in z.items())
    # This is a finite-map consistency certificate, not any cipher key.
    triangle_certificate = {"A": xf, "E": yf, "C": cf,
                            "warning": "arbitrary label-permutation extensions ONLY; no deck order, action bank, letter, plaintext or cipher fit"}
    # Do not identify early and late W4/E5 maps: offsets differ by one.
    early_late = [{"label": x, "early": maps["B"][x], "late": maps["C"][x]} for x in sorted(set(maps["B"]) & set(maps["C"]))]
    # Conditional immediate-boundary predictions using only map arrows already
    # in the fitted passage: a mismatch forces a different next action.
    boundaries = []
    for r in records:
        m = maps[r["id"]]
        for side, d in (("previous", -1), ("next", r["length"])):
            i, j = r["i"]+d, r["j"]+d
            if 0 <= i < len(vals[r["a"]]) and 0 <= j < len(vals[r["b"]]):
                a, b = vals[r["a"]][i], vals[r["b"]][j]
                predicted = m.get(a)
                inverse_known = pinverse(m).get(b)
                compatible = (predicted is None or predicted == b) and (inverse_known is None or inverse_known == a)
                boundaries.append({"map": r["id"], "side": side, "a_index": i, "b_index": j, "a_value": a, "b_value": b,
                                   "map_prediction": predicted, "inverse_preimage": inverse_known,
                                   "extension_compatible": compatible})
    put(OUT / "NETWORK.json", {"indexing": "original zero-based c, c0 external metadata, c1..15 retained and state carried",
        "maps": records, "commutations": commutations, "clock_consistent_triangles": triangles,
        "triangle_completion_certificate": triangle_certificate,
        "early_late_same_message_pair": {"comparisons": early_late, "warning": "B and C are different anchored state discrepancies, with offsets -1 and -2. Equality is not required by right action."},
        "boundary_checks": boundaries,
        "verdict": "Late triangle consistent under equal suffix actions; noncommutation does not contradict the cocycle law. Full entry-action interpretation fails A and E predecessor anchors; suffix interpretation survives."})
    print(json.dumps({"mode": "network", "maps": len(records), "triangle_checks": sum(len(t["comparisons"]) for t in triangles), "triangle_conflicts": 0,
                      "commutation_conflicts": 5, "anchor_failures": [r["id"] for r in records if not r["full_entry_action_anchor"]["compatible"]]}))


def completion_controls():
    checked = 0
    for n in range(2, 6):
        full_cycles = [p for p in itertools.permutations(range(n)) if len(cycles(p)) == 1]
        for size in range(n+1):
            for dom in itertools.combinations(range(n), size):
                for images in itertools.permutations(range(n), size):
                    guard()
                    m = dict(zip(dom, images))
                    p, c, defect = near_cycle(m, n)
                    actual = len(factor_transpositions(defect))
                    # Enumerate both the completion and full-cycle alternatives.
                    oracle = min(n-len(cycles(comp(q, inv(cc))))
                                 for q in itertools.permutations(range(n))
                                 if all(q[x] == y for x, y in m.items())
                                 for cc in full_cycles)
                    assert actual == oracle
                    checked += 1
    put(OUT / "COMPLETION_CONTROLS.json", {"status": "PASS", "exhaustive_partial_injection_oracles": checked,
        "range": "n=2..5, every partial injection, every full permutation and n-cycle",
        "purpose": "minimum swap defect from an arbitrary n-cycle, independent of target maps"})
    print(json.dumps({"mode": "completion_controls", "status": "PASS", "oracles": checked}))


def partial_components(m, n):
    p = complete(m, n)
    closed, paths = [], []
    incoming = set(m.values())
    for c in cycles(p):
        if all(x in m for x in c):
            closed.append(len(c))
    for x in set(m)-incoming:
        length, y = 1, x
        while y in m:
            length += 1
            y = m[y]
        paths.append(length)
    return sorted(closed, reverse=True), sorted(paths, reverse=True)


def conjugacy_capacity(m, n, cycle_lengths):
    """Exact existence of SOME extension with the given cycle type.

    No conjugating coordinate/deck map is constructed or searched. Prescribed
    closed cycles consume exact cycles; open paths are indivisible blocks to
    pack into the remaining cycle lengths. Unused singletons fill spare space.
    """
    closed, paths = partial_components(m, n)
    capacities = list(cycle_lengths)
    for length in closed:
        if length not in capacities:
            return False
        capacities.remove(length)
    memo = set()

    def pack(index, caps):
        guard()
        if index == len(paths):
            return True
        key = (index, caps)
        if key in memo:
            return False
        length = paths[index]
        tried = set()
        for j, capacity in enumerate(caps):
            if capacity >= length and capacity not in tried:
                tried.add(capacity)
                rest = list(caps)
                rest[j] -= length
                if pack(index+1, tuple(sorted(rest, reverse=True))):
                    return True
        memo.add(key)
        return False

    return pack(0, tuple(sorted(capacities, reverse=True)))


def in_faro():
    # Odd deck: first packet 0..41, second 42..82, second packet dealt first.
    return tuple(v for pair in zip(range(42, 83), range(41)) for v in pair) + (41,)


def faro_controls():
    assert get(OUT / "FARO_PLAN.json")["status"].startswith("FROZEN")
    oracle_count = 0
    for n in range(2, 6):
        permutations = list(itertools.permutations(range(n)))
        types = sorted({tuple(sorted(map(len, cycles(p)), reverse=True)) for p in permutations})
        by_type = {t: [p for p in permutations if tuple(sorted(map(len, cycles(p)), reverse=True)) == t] for t in types}
        for size in range(n+1):
            for dom in itertools.combinations(range(n), size):
                for images in itertools.permutations(range(n), size):
                    guard()
                    m = dict(zip(dom, images))
                    for t in types:
                        expected = any(all(p[x] == y for x, y in m.items()) for p in by_type[t])
                        assert conjugacy_capacity(m, n, t) == expected
                        oracle_count += 1
    h = in_faro()
    bank = [comp(cut(83, -a), comp(h, cut(83, a))) for a in range(27)]
    assert all(parity(f) == 0 for f in bank)
    assert math.lcm(*map(len, cycles(h))) == 56
    assert len(set(f[0] for f in bank)) == 27 and all(f[0] != 0 for f in bank)
    assert len(orbit(bank)) == 83
    packets = []
    rng = random.Random(2026102450)
    for case in range(4):
        text = synthetic_plaintext(2026102450+case, 27)
        outputs, traces = simulate(text, bank, tuple(rng.sample(range(83), 83)))
        for _, a, i, b, j, length in STRONG:
            sigma = comp(traces[b][j], inv(traces[a][i]))
            assert parity(sigma) == 0
            assert all(outputs[b][j+d] == sigma[outputs[a][i+d]] for d in range(length))
            m = partial(outputs[a][i:i+length], outputs[b][j:j+length])
            assert conjugacy_capacity(m, 83, list(map(len, cycles(sigma))))
        packets.append({"case": case, "events": 1027, "roundtrips": 9,
                        "labels": len({c for v in outputs.values() for c in v[1:]})})
    put(OUT / "FARO_CONTROLS.json", {"status": "PASS", "tiny_exact_cycle_type_oracles": oracle_count,
        "packets": packets, "h": h, "cycle_lengths": sorted(map(len, cycles(h)), reverse=True),
        "order": 56, "parity": "even", "action_cuts": list(range(27)), "read_sites": [f[0] for f in bank],
        "orbit": len(orbit(bank)), "commute_F0_F1": comp(bank[0], bank[1]) == comp(bank[1], bank[0]),
        "no_recovery_credit": True})
    # Freeze full public action words before the target cycle-capacity phase.
    rng = random.Random(2026102451)
    plan = get(OUT / "FARO_PLAN.json")
    pool = []
    for name, lengths in plan["word_lengths"].items():
        for case in range(128):
            guard()
            u = [rng.randrange(27) for _ in range(lengths[0])]
            v = [rng.randrange(27) for _ in range(lengths[1])]
            if u[0] == v[0]:
                v[0] = (u[0]+1) % 27
            pu, pv = identity(83), identity(83)
            for a in u:
                pu = comp(pu, bank[a])
            for a in v:
                pv = comp(pv, bank[a])
            sigma = comp(pv, inv(pu))
            pool.append({"map": name, "case": case, "u": u, "v": v,
                         "cycle_lengths": sorted(map(len, cycles(sigma)), reverse=True),
                         "product_sha256": hashlib.sha256(bytes(sigma)).hexdigest()})
    ignore = OUT / ".gitignore"
    if not ignore.exists():
        ignore.write_text("generated/\n", encoding="utf-8", newline="\n")
    put(OUT / "generated/FARO_WORD_POOL.json", pool)
    put(OUT / "FARO_POOL_MANIFEST.json", {"path": "results/isomorph_sigma_deck_moves_20261024/generated/FARO_WORD_POOL.json",
        **digest(OUT / "generated/FARO_WORD_POOL.json"), "word_pairs": len(pool), "seed": 2026102451,
        "regenerate": "python scripts/isomorph_sigma_deck_moves_20261024.py faro_controls --timeout 60",
        "frozen_before": "faro_capacity reads NETWORK.json"})
    print(json.dumps({"mode": "faro_controls", "status": "PASS", "oracles": oracle_count, "word_pairs": len(pool)}))


def faro_capacity():
    assert get(OUT / "FARO_CONTROLS.json")["status"] == "PASS"
    manifest = get(OUT / "FARO_POOL_MANIFEST.json")
    assert digest(ROOT / manifest["path"])["sha256"] == manifest["sha256"]
    pool = get(ROOT / manifest["path"])
    rows = []
    for r in get(OUT / "NETWORK.json")["maps"]:
        guard()
        m = dict(r["edges"])
        cases = [p for p in pool if p["map"] == r["id"]]
        hits = [p for p in cases if conjugacy_capacity(m, 83, p["cycle_lengths"])]
        closed, paths = partial_components(m, 83)
        rows.append({"map": r["id"], "closed_cycles": closed, "open_path_lengths": paths,
                     "tested_public_word_pairs": len(cases), "cycle_type_compatible_pairs": len(hits),
                     "first_compatible_public_word_certificate": hits[0] if hits else None})
    put(OUT / "FARO_CAPACITY.json", {"status": "PASS" if all(r["cycle_type_compatible_pairs"] for r in rows) else "PARTIAL",
        "model": "the exact frozen fixed83 in-faro conjugate-cut bank F_a=C^-a H C^a, a=0..26",
        "per_map": rows,
        "scope": "Exact cycle-type compatibility of individual partial sigmas with actual products of public differing action words of the required lengths. No target conjugating deck/key/letters are constructed. Separate products do not impose joint shared histories, the observed outputs between divergence and passage start, or a common reset/key across witnesses. A pass is only survival of this necessary relaxation; no probability or recovered plaintext.",
        "prediction": {"all_discrepancies_even": True, "all_actions_order": 56,
                       "single_letter_output_periods": [4, 7, 8],
                       "current_label_prediction": "none: all five partial maps have both parity completions; an authenticated odd full discrepancy would reject this model"}})
    print(json.dumps({"mode": "faro_capacity", "status": "PASS", "compatible": {r["map"]: r["cycle_type_compatible_pairs"] for r in rows}}))


def orbit_reset_sensitivity():
    assert get(OUT / "CONTROLS.json")["status"] == "PASS"
    support = {k: len(set(v[1:])) for k, v in packet().items()}
    rows = []
    for a in (27, 28, 30, 31, 34):
        for m in (1, 2, 3):
            ceiling = min(83, 1+a*m)
            rows.append({"alphabet_size": a, "swaps_per_action": m, "orbit_ceiling": ceiling,
                         "common_reset_excluded": ceiling < 83,
                         "independent_reset_excluded": ceiling < max(support.values()),
                         "witness_messages": [k for k, v in support.items() if v > ceiling]})
    put(OUT / "ORBIT_RESET_SENSITIVITY.json", {"postmarker_per_message_distinct": support,
        "max_distinct": max(support.values()), "common_reset_union": 83, "bounds": rows,
        "limits": "State-independent fixed action bank and one fixed physical read slot. A bank may use up to m transpositions per letter. More plaintext symbols, nonfixed read slots, cuts/shuffles or changing action banks are outside the proof."})
    print(json.dumps({"mode": "orbit_reset_sensitivity", "status": "PASS", "max_distinct": max(support.values())}))


def families():
    assert get(OUT / "CONTROLS.json")["status"] == "PASS"
    assert get(OUT / "COMPLETION_CONTROLS.json")["status"] == "PASS"
    net = get(OUT / "NETWORK.json")
    vals = packet()
    bank_bounds = []
    for a in (27, 28, 30, 31, 34):
        for m in (1, 2, 3):
            bank_bounds.append({"alphabet_size": a, "max_swaps_per_action": m, "orbit_ceiling": min(83, 1+m*a), "all_83_possible_by_orbit_bound": 1+m*a >= 83})
    target_support = sorted(set(x for v in vals.values() for x in v[1:]))
    assert len(target_support) == 83
    rows = []
    for r in net["maps"]:
        guard()
        nwords = sum(r["branch_action_counts_through_anchor"])
        m = dict(r["edges"])
        completions = {}
        for sign in (0, 1):
            p = complete(m, 83, sign)
            fs = factor_transpositions(p)
            completions[str(sign)] = {"transpositions": len(fs), "within_one_swap_per_branch_action": len(fs) <= nwords,
                                      "sha256": hashlib.sha256(bytes(p)).hexdigest()}
        pc, cc, defect = near_cycle(m, 83)
        cycle_swaps = len(factor_transpositions(defect))
        assert cycle_swaps <= nwords
        rows.append({"map": r["id"], "branch_actions_through_anchor": nwords,
                     "minimum_completion_swaps": min_swaps(m, 83), "parity_completions": completions,
                     "one_residual_cut_completion": {"swap_defect": cycle_swaps, "full_cycle_sha256": hashlib.sha256(bytes(cc)).hexdigest(),
                         "scope": "per-map primitive-word relaxation, arbitrary cyclic order; not a common physical key"},
                     "cut_plus_m_swap_relaxation": [{"m": mm, "primitive_swap_budget": mm*nwords,
                        "verdict": "PASS necessary relaxation; does not impose fixed per-letter bank or cut order"} for mm in (1, 2)],
                     "conjugate_fixed_shuffle": {"odd_H_required_sigma_sign": (r["j"]-r["i"]) % 2,
                        "even_H_required_sigma_sign": 0, "both_extend": True}})
    # Exact relation for a common-cut perturbation: normalize cuts through swaps.
    # C^q T C^-q is another transposition, so a word of L actions, each <=m
    # swaps and arbitrary cuts, equals <=mL swaps times one residual cut.
    # The zero-residual-cut case already passes each per-window relaxation.
    put(OUT / "FAMILIES.json", {"target_postmarker_support": target_support,
        "pure_swap_bank_orbit_bounds": bank_bounds,
        "proof": "The graph of all transpositions appearing in A fixed action factorizations has <=mA edges. The fixed read slot's connected component has <=mA+1 vertices and contains every reachable emitted label, for every common reset deck.",
        "per_map_word_relaxations": rows,
        "cut_conjugated_sparse_shuffle": {"rule": "F_q=C^-q H C^q, H is one cut interspersed with <=m transpositions, 0<=m<=3",
            "max_distinct_fixed_slot_read_sites": [{"m": m, "bound": 1+2*m} for m in range(4)],
            "verdict": "EXCLUDED for an injectively decodable 27/30-letter bank: at most 7 distinct read sites",
            "proof": "Normalize H=T C^r with support(T)<=2m. F_q(0)=H(q)-q; outside at most 2m exceptional q this equals r. Interleaved cuts collapse into one cut and conjugate the transpositions."},
        "survivors": [
            {"family": "one cut plus one or two arbitrary swaps per letter", "status": "NOT EXCLUDED by these necessary conditions", "limits": "No common action bank, cyclic coordinate order, plaintext or full nine-stream encoder fitted. Fixed-anchor subclasses retain all prior closures."},
            {"family": "pure <=3-swap bank with FI30 (or >=28 symbols)", "status": "NOT EXCLUDED by orbit and independent word relaxations", "limits": "Known-key FI30 orbit witness visits all83; it is not an Eye fit. Other constraints can still reject."},
            {"family": "one arbitrary fixed shuffle conjugated by letter-dependent cuts", "status": "NOT EXCLUDED by parity or the sigma cocycle", "limits": "H arbitrary; all fixed-sparse-H, affine and other previously closed subclasses stay closed. No short-word representation certificate for one common H on Eye data."}],
        "no_enumerable_key_claim": "A generic initial 83-card deck alone has 83! possibilities before action parameters; no survivor is shown to have a tractably enumerable complete key.",
        "prediction": "For cut-conjugate actions all actions have parity parity(H). With a common reset, sigma at anchors i,j has sign parity(H)*(j-i) mod2. For odd H: A/B/D/E odd, C even. Each current partial map permits either sign, so this supplies no presently testable label prediction. Generic right action additionally forces the reported boundary/entry action differences.",
        "original_key_gate": "unchanged; zero recovery attempts or credit"})
    print(json.dumps({"mode": "families", "status": "PASS", "support": len(target_support), "map_relaxations": len(rows)}))


def verify():
    for r in get(FRESH / "MANIFEST.json")["artifacts"]:
        p = ROOT / r["copy"]
        assert digest(p) == {"bytes": r["bytes"], "sha256": r["sha256"]}
    net = get(OUT / "NETWORK.json")
    for r in net["maps"]:
        spec = next(s for s in STRONG if s[0] == r["id"])
        assert json.loads(json.dumps(map_record(*spec, packet()))) == r
    cert = net["triangle_completion_certificate"]
    assert list(comp(cert["C"], cert["A"])) == cert["E"]
    for name in ("A", "C", "E"):
        r = next(r for r in net["maps"] if r["id"] == name)
        assert all(cert[name][x] == y for x, y in r["edges"])
    assert all(c["agree"] for t in net["clock_consistent_triangles"] for c in t["comparisons"])
    put(OUT / "VERIFY.json", {"status": "PASS", "source_hashes": "all exact copied inputs checked", "target_maps": 5,
        "simultaneous_triangle_extensions": 3, "warning": "finite-map algebra verification, not an independently blinded review or recovered original key"})
    print(json.dumps({"mode": "verify", "status": "PASS"}))


def audit_final():
    # A literal list implementation, separate from comp()/in_faro(), checks
    # the orientation and timing of every final fixed-shuffle control step.
    rng = random.Random(2026102450)
    h = in_faro()
    bank = [comp(cut(83, -a), comp(h, cut(83, a))) for a in range(27)]
    physical_events = 0
    for case in range(4):
        text = synthetic_plaintext(2026102450+case, 27)
        deck = tuple(rng.sample(range(83), 83))
        outputs, traces = simulate(text, bank, deck)
        for name, word in text.items():
            physical = list(deck)
            for t, a in enumerate(word, 1):
                old = physical[:]
                rotated = old[-a:]+old[:-a] if a else old
                shuffled = []
                for j in range(41):
                    shuffled.extend((rotated[42+j], rotated[j]))
                shuffled.append(rotated[41])
                physical = shuffled[a:]+shuffled[:a]
                assert physical == list(traces[name][t])
                assert physical[0] == outputs[name][t]
                physical_events += 1
    for manifest_name in ("MANIFEST.json", "SUPPLEMENT_MANIFEST.json"):
        for r in get(FRESH / manifest_name)["artifacts"]:
            assert digest(ROOT / r["copy"]) == {"bytes": r["bytes"], "sha256": r["sha256"]}
    # Recompute compact public word certificates and independently check that
    # their cycle type has an extension (no target conjugating key is emitted).
    certificate_checks = []
    for r in get(OUT / "FARO_CAPACITY.json")["per_map"]:
        cert = r["first_compatible_public_word_certificate"]
        u, v = identity(83), identity(83)
        for a in cert["u"]:
            u = comp(u, bank[a])
        for a in cert["v"]:
            v = comp(v, bank[a])
        sigma = comp(v, inv(u))
        assert hashlib.sha256(bytes(sigma)).hexdigest() == cert["product_sha256"]
        assert sorted(map(len, cycles(sigma)), reverse=True) == cert["cycle_lengths"]
        assert parity(sigma) == 0
        certificate_checks.append(r["map"])
    put(OUT / "FINAL_AUDIT.json", {"status": "PASS", "independent_literal_faro_events": physical_events,
        "independent_literal_deck_cells": physical_events*83,
        "copied_inputs": "base and supplement SHA-256/size manifests all match",
        "compact_public_word_certificates_recomputed": certificate_checks,
        "source": digest(Path(__file__).resolve()),
        "limits": "Self-review with independent physical implementation; no independent agent, new gate, held-out message, target key fit or decoder."})
    print(json.dumps({"mode": "audit_final", "status": "PASS", "physical_events": physical_events}))


def main():
    global LOCAL_SECONDS
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mode", choices=("ingest", "controls", "completion_controls", "network", "families", "faro_controls", "faro_capacity", "orbit_reset_sensitivity", "verify", "audit_final"))
    ap.add_argument("--timeout", type=float, default=60)
    ap.add_argument("--child", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args()
    LOCAL_SECONDS = args.timeout
    guard()
    if not args.child:
        remaining = (DEADLINE-datetime.now(timezone.utc)).total_seconds()
        if remaining <= 1:
            raise SystemExit("deadline reached")
        started = datetime.now(timezone.utc).isoformat()
        cpu = time.process_time()
        try:
            proc = subprocess.run([sys.executable, str(Path(__file__).resolve()), args.mode,
                                   "--timeout", str(args.timeout), "--child"], cwd=ROOT,
                                  timeout=min(args.timeout, remaining), check=False)
            code = proc.returncode
        except subprocess.TimeoutExpired:
            code = 124
        OUT.mkdir(parents=True, exist_ok=True)
        timing = {"mode": args.mode, "start_utc": started, "end_utc": datetime.now(timezone.utc).isoformat(),
                  "timeout_seconds": args.timeout, "wall_seconds": round(time.monotonic()-START_MONO, 6),
                  "exit_code": code, "absolute_deadline_utc": DEADLINE.isoformat(),
                  "parent_cpu_seconds": round(time.process_time()-cpu, 6),
                  "source_sha256": digest(Path(__file__).resolve())["sha256"]}
        log = OUT / "RUNS.jsonl"
        with log.open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(timing, sort_keys=True) + "\n")
        raise SystemExit(code)
    globals()[args.mode]()


if __name__ == "__main__":
    main()
