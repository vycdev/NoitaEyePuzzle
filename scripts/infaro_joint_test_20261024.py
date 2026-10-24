"""Owner-authorized joint cut-conjugate feasibility; never decodes Eye text."""
from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path
import random
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/infaro_joint_test_20261024"
DEPS = OUT / "generated/deps"
DATA = ROOT / "results/fresh_eyes_20261024/VALUES.json"
DEADLINE = datetime(2026, 10, 24, 15, 2, 39, tzinfo=timezone.utc)
STRONG = [("A", "east4", 68, "west4", 71, 34),
          ("B", "west4", 34, "east5", 33, 33),
          ("C", "west4", 68, "east5", 66, 33),
          ("D", "west1", 29, "east2", 34, 28),
          ("E", "east4", 68, "east5", 69, 30)]
START = time.monotonic()
LOCAL = 60


def guard():
    if time.monotonic() - START >= LOCAL or datetime.now(timezone.utc) >= DEADLINE:
        raise TimeoutError("local or absolute wall-clock deadline")


def get(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def digest(p):
    data = p.read_bytes()
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def put(name, obj):
    guard()
    p = OUT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(obj, indent=2, sort_keys=True) + "\n"
    if p.exists() and p.read_text(encoding="utf-8") != data:
        raise ValueError("refusing to overwrite differing receipt: " + str(p))
    p.write_text(data, encoding="utf-8", newline="\n")


def comp(p, q):
    return tuple(p[q[x]] for x in range(len(p)))


def inv(p):
    q = [0] * len(p)
    for x, y in enumerate(p):
        q[y] = x
    return tuple(q)


def faro(n, kind="in"):
    k = (n + 1) // 2
    h = []
    for j in range(n // 2):
        h.extend((k+j, j) if kind == "in" else (j, k+j))
    h.append(k-1)
    return tuple(h)


def action(h, q):
    n = len(h)
    return tuple((h[(x+q) % n]-q) % n for x in range(n))


class Union:
    def __init__(self, xs):
        self.p = {x: x for x in xs}

    def find(self, x):
        if self.p[x] != x:
            self.p[x] = self.find(self.p[x])
        return self.p[x]

    def join(self, x, y):
        self.p[self.find(x)] = self.find(y)


def target_geometry(all_nine=False):
    values = get(DATA)["messages"]
    if all_nine:
        return {k: v[1:] for k, v in values.items()}
    ends = {}
    for _, a, i, b, j, length in STRONG:
        ends[a] = max(ends.get(a, 0), i+length)
        ends[b] = max(ends.get(b, 0), j+length)
    return {k: values[k][1:end] for k, end in ends.items()}


def geometry(values, spans=STRONG):
    """Output-prefix trie plus union of shared *suffix* actions only.

    Packet sequences start with original c1; passage indices remain original c.
    No equality of outputs after divergence is treated as action equality.
    """
    nodes = [{"parent": None, "label": None, "children": {}}]
    paths = {}
    for name, seq in values.items():
        path, node = [], 0
        for c in seq:
            children = nodes[node]["children"]
            if c not in children:
                children[c] = len(nodes)
                nodes.append({"parent": node, "label": c, "children": {}})
            node = children[c]
            path.append(node)
        paths[name] = path
    uf = Union(range(1, len(nodes)))
    joins = 0
    for _, a, i, b, j, length in spans:
        if a not in paths or b not in paths:
            continue
        for d in range(1, length):
            if i+d <= len(paths[a]) and j+d <= len(paths[b]):
                uf.join(paths[a][i+d-1], paths[b][j+d-1])
                joins += 1
    live = [set() for _ in nodes]
    for node in range(len(nodes)-1, 0, -1):
        live[node].add(nodes[node]["label"])
        live[nodes[node]["parent"]].update(live[node])
    return nodes, paths, uf, live, joins


def public_packet(seed, n=83, alphabet=3, kind="in", all_nine=False, shuffle=None):
    """Exact target lengths/opening tree and all five suffix geometries.

    Uses target *geometry* only. Full public artificial actions are regenerated,
    never language. Random coloring honors fork and entry distinctions.
    """
    values = target_geometry(all_nine)
    nodes, paths, uf, _, _ = geometry(values)
    rng = random.Random(seed)
    h = tuple(shuffle) if shuffle is not None else faro(n, kind)
    by_site = {}
    for q in range(n):
        site = action(h, q)[0]
        if site:
            by_site.setdefault(site, q)
    cuts = rng.sample(list(by_site.values()), alphabet)
    groups = sorted({uf.find(x) for x in range(1, len(nodes))})
    forbidden = defaultdict(set)
    for parent in nodes:
        kids = list(parent["children"].values())
        for a, b in itertools.combinations(kids, 2):
            a, b = uf.find(a), uf.find(b)
            forbidden[a].add(b)
            forbidden[b].add(a)
    for _, a, i, b, j, _ in STRONG:
        if a in paths and b in paths:
            x, y = uf.find(paths[a][i-1]), uf.find(paths[b][j-1])
            forbidden[x].add(y)
            forbidden[y].add(x)
    colors = {}
    for x in sorted(groups, key=lambda x: (-len(forbidden[x]), x)):
        options = [q for q in cuts if q not in {colors.get(y) for y in forbidden[x]}]
        if not options:
            raise ValueError("public geometry needs a larger alphabet")
        colors[x] = rng.choice(options)
    deck = tuple(rng.sample(range(n), n))
    public, words = {}, {}
    for name, path in paths.items():
        state, seq, word = deck, [], []
        for node in path:
            q = colors[uf.find(node)]
            state = comp(state, action(h, q))
            seq.append(state[0])
            word.append(q)
        public[name], words[name] = seq, word
    return public, words, deck, cuts


def z3_api():
    sys.path.insert(0, str(DEPS))
    import z3
    return z3


def structural_conflicts(values, spans=STRONG):
    conflicts = []
    for name, a, i, b, j, length in spans:
        if a not in values or b not in values:
            continue
        forward, reverse = {}, {}
        for t in range(length):
            x, y = values[a][i+t-1], values[b][j+t-1]
            if x in forward and forward[x][0] != y:
                conflicts.append({"map": name, "source": x, "targets": [forward[x][0], y],
                                  "offsets": [forward[x][1], t]})
            if y in reverse and reverse[y][0] != x:
                conflicts.append({"map": name, "target": y, "sources": [reverse[y][0], x],
                                  "offsets": [reverse[y][1], t]})
            forward[x], reverse[y] = (y, t), (x, t)
    return conflicts


def build(values, n=83, alphabet=30, kind="in", spans=STRONG,
          words=None, fixed_deck=None, shared_h=None):
    """Exact finite-domain constraints; unknown initial positions are a gauge.

    All live labels follow the inverse slot action. Dropped labels never emit
    below that node, so no equations for them are needed. Injectivity follows
    from one initial injection and bijective actions; it is not re-assumed.
    No target model()/plaintext extraction occurs in the target entry point.
    """
    z3 = z3_api()
    bits = (n-1).bit_length()
    wide = bits+1
    val = lambda x: z3.BitVecVal(x, bits)
    wval = lambda x: z3.BitVecVal(x, wide)
    ext = lambda x: z3.ZeroExt(1, x)
    bounded = lambda x: z3.ULT(x, val(n))
    solver = z3.Then(z3.With("simplify", blast_distinct=True), "propagate-values", "bit-blast", "sat").solver()
    if structural_conflicts(values, spans):
        solver.add(z3.BoolVal(False))
    nodes, paths, uf, live, joins = geometry(values, spans)
    roots = sorted({uf.find(x) for x in range(1, len(nodes))})
    cuts = {x: z3.BitVec("q_"+str(x), bits) for x in roots}
    allowed = [z3.Bool("cut_allowed_"+str(q)) for q in range(n)]
    solver.add(z3.PbLe([(x, 1) for x in allowed], alphabet))
    h = tuple(shared_h) if shared_h is not None else faro(n, kind)
    sites = defaultdict(list)
    for q in range(n):
        site = action(h, q)[0]
        if not site:
            solver.add(z3.Not(allowed[q]))
        else:
            sites[site].append(allowed[q])
    for group in sites.values():
        if len(group) > 1:
            solver.add(z3.AtMost(*group, 1))

    def lookup(leaves, index):
        leaves = list(leaves) + [leaves[0]] * ((1 << bits)-len(leaves))
        for bit in range(bits):
            test = z3.Extract(bit, bit, index) == z3.BitVecVal(1, 1)
            leaves = [z3.If(test, leaves[j+1], leaves[j]) for j in range(0, len(leaves), 2)]
        return leaves[0]

    for q in cuts.values():
        solver.add(bounded(q), lookup(allowed, q))

    def inverse_update(y, q):
        # For n=83 the explicit faro inverse is cheap piecewise arithmetic.
        u = ext(y) + ext(q)
        u = z3.If(z3.UGE(u, wval(n)), u-wval(n), u)
        if n == 83 and kind == "in" and shared_h is None:
            v = z3.If(z3.ULE(u, wval(40)), u+u+wval(1),
                      z3.If(u == wval(41), wval(82), u+u-wval(84)))
        elif n == 83 and kind == "out" and shared_h is None:
            v = u+u
            v = z3.If(z3.UGE(v, wval(n)), v-wval(n), v)
        else:
            v = ext(lookup([val(x) for x in inv(h)], z3.Extract(bits-1, 0, u)))
        v = z3.If(z3.UGE(v, ext(q)), v-ext(q), v+wval(n)-ext(q))
        return z3.Extract(bits-1, 0, v)

    def pull(y, q):
        u = ext(y)+ext(q)
        u = z3.If(z3.UGE(u, wval(n)), u-wval(n), u)
        if n == 83 and kind == "in" and shared_h is None:
            half = z3.LShR(u, 1)
            even = z3.Extract(0, 0, u) == z3.BitVecVal(0, 1)
            v = z3.If(u == wval(82), wval(41),
                      z3.If(even, half+wval(42), half))
        elif n == 83 and kind == "out" and shared_h is None:
            half = z3.LShR(u, 1)
            even = z3.Extract(0, 0, u) == z3.BitVecVal(0, 1)
            v = z3.If(even, half, half+wval(42))
        else:
            v = ext(lookup([val(x) for x in h], z3.Extract(bits-1, 0, u)))
        v = z3.If(z3.UGE(v, ext(q)), v-ext(q), v+wval(n)-ext(q))
        return z3.Extract(bits-1, 0, v)

    states = [{} for _ in nodes]
    states[0] = {c: z3.BitVec("initial_position_"+str(c), bits) for c in sorted(live[0])}
    solver.add(*(bounded(x) for x in states[0].values()), z3.Distinct(*states[0].values()))
    if fixed_deck is not None:
        initial = inv(fixed_deck)
        solver.add(*(x == val(initial[c]) for c, x in states[0].items()))
    equations = 0
    for node in range(1, len(nodes)):
        guard()
        q = cuts[uf.find(node)]
        parent = nodes[node]["parent"]
        observed = nodes[node]["label"]
        for c in sorted(live[node]):
            y = val(0) if c == observed else z3.BitVec(f"position_{node}_{c}", bits)
            states[node][c] = y
            solver.add(bounded(y), states[parent][c] == pull(y, q))
            equations += 1
    if words is not None:
        for name, path in paths.items():
            for node, q in zip(path, words[name]):
                solver.add(cuts[uf.find(node)] == val(q))
    stats = {"messages": len(values), "events": sum(map(len, values.values())),
             "trie_nodes": len(nodes)-1, "anonymous_action_variables": len(roots),
             "shared_suffix_unions": joins, "live_position_equations": equations,
             "initial_observed_labels": len(live[0]), "alphabet_capacity": alphabet,
             "n": n, "kind": kind, "equation_direction": "backward pull", "backend": "simplify/propagate-values/bit-blast/sat", "solver_version": z3.get_version_string()}
    return solver, cuts, states, paths, stats


def check(solver, seconds):
    guard()
    seconds = min(seconds, LOCAL-(time.monotonic()-START)-1,
                  (DEADLINE-datetime.now(timezone.utc)).total_seconds()-1)
    if seconds <= 0:
        raise TimeoutError("no solver time remains")
    solver.set(timeout=int(seconds*1000), random_seed=20261024)
    start = time.monotonic()
    verdict = str(solver.check())
    row = {"verdict": verdict, "solver_timeout_seconds": seconds,
           "solve_wall_seconds": round(time.monotonic()-start, 6)}
    if verdict == "unknown":
        row["reason"] = solver.reason_unknown()
    row["statistics"] = str(solver.statistics())
    return row


def trace_verify(values, words, deck, kind="in", spans=STRONG):
    """Independent literal cut/interleave implementation and all shared roots."""
    n = len(deck)
    k = (n+1)//2
    total = 0
    for name, seq in values.items():
        d = list(deck)
        for c, q in zip(seq, words[name]):
            # D o C^-q, then D o H, then D o C^q.
            r = d[-q:]+d[:-q] if q else d[:]
            out = []
            for j in range(n//2):
                out.extend((r[k+j], r[j]) if kind == "in" else (r[j], r[k+j]))
            out.append(r[k-1])
            d = out[q:]+out[:q]
            assert d[0] == c
            total += 1
    _, paths, uf, _, _ = geometry(values, spans)
    seen = {}
    for name, path in paths.items():
        for node, q in zip(path, words[name]):
            group = uf.find(node)
            assert group not in seen or seen[group] == q
            seen[group] = q
    return total


def controls():
    z3 = z3_api()
    arithmetic = 0
    for kind in ("in", "out"):
        h = faro(83, kind)
        hi = inv(h)
        for q in range(83):
            for y in range(83):
                u = (y+q) % 83
                if kind == "in":
                    v = 2*u+1 if u <= 40 else 82 if u == 41 else 2*u-84
                else:
                    v = (2*u) % 83
                assert v == hi[u]
                assert (v-q) % 83 == inv(action(h, q))[y]
                arithmetic += 1
    # Complete tiny finite oracle, same unknown-deck/action formulation.
    tiny = []
    n = 5
    h = faro(n)
    legal = [q for q in range(n) if action(h, q)[0] != 0]
    possible = set()
    for deck in itertools.permutations(range(n)):
        for q1, q2, q3 in itertools.product(legal, repeat=3):
            qs = {q1, q2, q3}
            if len(qs) > 2 or len({action(h, q)[0] for q in qs}) != len(qs):
                continue
            d, seq = deck, []
            for q in (q1, q2, q3):
                d = comp(d, action(h, q))
                seq.append(d[0])
            possible.add(tuple(seq))
    for seq in itertools.product(range(n), repeat=3):
        guard()
        s, _, _, _, stats = build({"toy": list(seq)}, n=n, alphabet=2, spans=[])
        answer = str(s.check())
        assert (answer == "sat") == (seq in possible), (seq, answer, seq in possible, s.reason_unknown())
        tiny.append(answer)
    put("CONTROLS.json", {"status": "PASS", "all_scalar_inverse_cases": arithmetic,
        "tiny_exhaustive_packets": len(tiny), "tiny_sat": tiny.count("sat"),
        "tiny_unsat": tiny.count("unsat"), "tiny_physical_keys_enumerated": "all 5! decks and legal two-cut-bank words of length 3",
        "no_gate_credit": "finite encoding validation, no original-key recovery"})
    print(json.dumps({"controls": "PASS", "arithmetic": arithmetic, "tiny": len(tiny)}))


def public_controls(kind="in", free=False):
    rows = []
    for seed in (2026102401, 2026102402):
        values, words, deck, bank = public_packet(seed, alphabet=5, kind=kind)
        events = trace_verify(values, words, deck, kind)
        s, cuts, states, paths, stats = build(values, alphabet=30, kind=kind,
            words=None if free else words)
        row = {"seed": seed, "public_cut_bank": bank, "events_literal_verified": events,
               "encoding": stats, "supplied_public_words": not free, **check(s, 60 if free else 10)}
        if row["verdict"] == "sat":
            # Public controls only: recover a witness and independently replay it.
            model = s.model()
            _, _, uf, _, _ = geometry(values)
            recovered = {name: [model.eval(cuts[uf.find(node)]).as_long() for node in path]
                         for name, path in paths.items()}
            initial = {c: model.eval(x).as_long() for c, x in states[0].items()}
            missing = iter(sorted(set(range(83))-set(initial.values())))
            d = [None]*83
            for c, x in initial.items():
                d[x] = c
            absent = iter(sorted(set(range(83))-set(initial)))
            for i in range(83):
                if d[i] is None:
                    d[i] = next(absent)
            assert sorted(d) == list(range(83))
            row["recovered_public_witness_replayed_events"] = trace_verify(values, recovered, d, kind)
        rows.append(row)
    put(f"PUBLIC_{kind.upper()}_{'FREE' if free else 'WORDS'}_V4.json", {"cases": rows,
        "limits": "Public artificial controls, no original-key identifiability or gate credit. Supplied-word controls validate equations; free controls use exactly the target unknown-word formulation."})
    print(json.dumps({"public_controls": kind, "free": free, "verdicts": [r["verdict"] for r in rows]}))


def joint_controls():
    n, alphabet = 5, 2
    h = faro(n)
    actions = [action(h, q) for q in range(n)]
    sites = [f[0] for f in actions]
    span = [("toy_joint", "left", 2, "right", 2, 2)]
    possible = set()
    physical = 0
    for cuts in itertools.product(range(n), repeat=4):
        bank = set(cuts)
        if len(bank) > alphabet or 0 in {sites[q] for q in bank} or len({sites[q] for q in bank}) != len(bank):
            continue
        a, b, c, d = cuts
        for deck in itertools.permutations(range(n)):
            guard()
            physical += 1
            first = comp(deck, actions[a])
            left = comp(first, actions[b])
            right = comp(first, actions[c])
            packet = ((first[0], left[0], comp(left, actions[d])[0]),
                      (first[0], right[0], comp(right, actions[d])[0]))
            possible.add(packet)
    sat_count = 0
    for tail in itertools.product(range(n), repeat=4):
        packet = ((0, tail[0], tail[1]), (0, tail[2], tail[3]))
        s, *_ = build({"left": list(packet[0]), "right": list(packet[1])},
                      n=n, alphabet=alphabet, spans=span)
        result = str(s.check())
        assert result in ("sat", "unsat"), (tail, result, s.reason_unknown())
        assert (result == "sat") == (packet in possible), (packet, result, packet in possible)
        sat_count += result == "sat"
    # Deliberately corrupt repeated arrows in two exact-sized public packets.
    negative = []
    for seed in (2026102401, 2026102402):
        values, words, deck, bank = public_packet(seed, alphabet=5)
        assert not structural_conflicts(values)
        name, a, i, b, j, length = STRONG[0]
        seen = {}
        for t in range(length):
            x = values[a][i+t-1]
            if x in seen:
                old = values[b][j+t-1]
                values[b][j+t-1] = (old+1) % 83
                break
            seen[x] = t
        conflicts = structural_conflicts(values)
        assert conflicts
        s, *_ = build(values, alphabet=30)
        row = check(s, 5)
        assert row["verdict"] == "unsat"
        negative.append({"seed": seed, "planted_change": {"message": b, "index_c": j+t, "old": old, "new": (old+1) % 83},
                         "conflict_certificate": conflicts[0], **row})
    put("JOINT_CONTROLS_V4.json", {"status": "PASS", "tiny_joint_packets": 625,
        "tiny_joint_sat": sat_count, "tiny_joint_unsat": 625-sat_count,
        "tiny_physical_keys_enumerated": physical, "tiny_geometry": "three events per branch, one common reset/prefix event, differing free entries, common final action",
        "full_geometry_planted_contradictions": negative,
        "range_bounds": "Every live coordinate, not only initial positions, lies in 0..n-1.",
        "limits": "Correctness checks, no original-key recovery or gate credit."})
    print(json.dumps({"joint_controls": "PASS", "tiny": 625, "sat": sat_count, "planted_rejected": len(negative)}))


def public_tiny_geometry():
    rows = []
    for seed in (2026102405, 2026102406):
        values, words, deck, cuts = public_packet(seed, n=5, alphabet=3)
        events = trace_verify(values, words, deck)
        n, h = 5, faro(5)
        legal_banks = [bank for bank in itertools.combinations(range(n), 3)
                       if len({action(h, q)[0] for q in bank}) == 3
                       and 0 not in {action(h, q)[0] for q in bank}]
        witnesses = []
        _, paths, uf, _, _ = geometry(values)
        tested = 0
        for bank in legal_banks:
            site_to_cut = {action(h, q)[0]: q for q in bank}
            for initial in itertools.permutations(range(n)):
                tested += 1
                guard()
                groups, good = {}, True
                for name, seq in values.items():
                    d = initial
                    for node, c in zip(paths[name], seq):
                        site = d.index(c)
                        if site not in site_to_cut:
                            good = False
                            break
                        q = site_to_cut[site]
                        group = uf.find(node)
                        if group in groups and groups[group] != q:
                            good = False
                            break
                        groups[group] = q
                        d = comp(d, action(h, q))
                    if not good:
                        break
                if good:
                    witnesses.append((tuple(bank), initial))
        assert (tuple(sorted(cuts)), deck) in witnesses
        s, qvars, states, paths, stats = build(values, n=5, alphabet=3)
        result = check(s, 30)
        assert result["verdict"] == "sat", result
        model = s.model()
        _, _, uf, _, _ = geometry(values)
        recovered = {name: [model.eval(qvars[uf.find(node)]).as_long() for node in path]
                     for name, path in paths.items()}
        recovered_deck = [None]*n
        for c, p in states[0].items():
            recovered_deck[model.eval(p).as_long()] = c
        assert sorted(recovered_deck) == list(range(n))
        assert trace_verify(values, recovered, recovered_deck) == events
        rows.append({"seed": seed, "encoding": stats, "events_recovered_and_replayed": events,
                     "complete_public_keys_enumerated": tested,
                     "complete_feasible_public_key_count": len(witnesses),
                     "original_public_key_present_in_complete_set": True, **result})
    put("PUBLIC_TINY_FULL_GEOMETRY.json", {"status": "PASS", "cases": rows,
        "information": "Fully unknown public action words and initial decks, same 420-event geometry/all five shared suffixes, five positions/three anonymous actions. This is a small-field correctness/calibration control, not83-position capability or original-key gate credit."})
    print(json.dumps({"public_tiny_geometry": "PASS", "complete_counts": [r["complete_feasible_public_key_count"] for r in rows]}))


def out_controls():
    checks = []
    for seed in (2026102403, 2026102404):
        values, words, deck, cuts = public_packet(seed, alphabet=5, kind="out")
        events = trace_verify(values, words, deck, "out")
        x = inv(deck)
        arrows = 0
        for name, a, i, b, j, length in STRONG:
            slope = pow(42, j-i, 83)
            intercepts = {(x[y]-slope*x[z]) % 83 for z, y in
                          zip(values[a][i-1:i+length-1], values[b][j-1:j+length-1])}
            assert len(intercepts) == 1, (name, intercepts)
            arrows += length
        checks.append({"seed": seed, "public_cut_bank": cuts, "literal_events": events,
                       "physical_coordinate_arrow_checks": arrows})
    result = get(OUT / "OUTFARO_LINEAR.json")
    target = get(DATA)["messages"]
    coefficient_sum = [0]*88
    for term in result["certificate"]:
        e = term["equation"]
        k = next(k for k, spec in enumerate(STRONG) if spec[0] == e["map"])
        _, a, i, b, j, length = STRONG[k]
        assert (e["source"], e["target"]) in set(zip(target[a][i:i+length], target[b][j:j+length]))
        assert e["slope"] == pow(42, j-i, 83)
        weight = term["coefficient_mod83"]
        coefficient_sum[e["target"]] += weight
        coefficient_sum[e["source"]] -= weight*e["slope"]
        coefficient_sum[83+k] -= weight
    expected = [0]*88
    a, b = result["forced_collision"]
    expected[a], expected[b] = 1, 82
    assert [v % 83 for v in coefficient_sum] == expected
    put("OUTFARO_CONTROLS_AND_VERIFY.json", {"status": "PASS", "public_full_geometry_cases": checks,
        "certificate_terms_independently_summed": len(result["certificate"]),
        "forced_collision": [a, b], "verified_without_elimination_or_solver": True,
        "order_disclosure": "Development algebra first produced the target certificate; these public positive controls and direct certificate verification precede final exclusion reporting. No fresh/blind claim.",
        "overlap": "Out-faro is an affine subclass already conditionally closed by earlier broader affine work. This 24-term fixed-slope certificate is a precise specialization, not a newly excluded broader family."})
    print(json.dumps({"out_controls": "PASS", "public_cases": len(checks), "certificate_terms": len(result["certificate"])}))


def cycles(p):
    seen, groups = set(), []
    for x in range(len(p)):
        if x in seen:
            continue
        group, y = [], x
        while y not in seen:
            seen.add(y)
            group.append(y)
            y = p[y]
        groups.append(group)
    return groups


def capacity(m, n, cycle_lengths):
    """Port of the preceding sigma note's exact single-map cycle packing."""
    incoming = set(m.values())
    paths, closed, seen = [], [], set()
    for x in set(m)-incoming:
        y, length = x, 1
        while y in m:
            seen.add(y)
            length += 1
            y = m[y]
        seen.add(y)
        paths.append(length)
    for x in set(m)-seen:
        if x in seen:
            continue
        y, length = x, 0
        while y not in seen:
            seen.add(y)
            length += 1
            y = m[y]
        assert y == x
        closed.append(length)
    caps = list(cycle_lengths)
    for length in closed:
        if length not in caps:
            return False
        caps.remove(length)
    paths.sort(reverse=True)
    memo = set()
    def pack(i, remaining):
        guard()
        if i == len(paths):
            return True
        if (i, remaining) in memo:
            return False
        tried = set()
        for k, available in enumerate(remaining):
            if available >= paths[i] and available not in tried:
                tried.add(available)
                rest = list(remaining)
                rest[k] -= paths[i]
                if pack(i+1, tuple(sorted(rest, reverse=True))):
                    return True
        memo.add((i, remaining))
        return False
    return pack(0, tuple(sorted(caps, reverse=True)))


def bridge():
    rng = random.Random(2026102471)
    oracle = 0
    for n in range(2, 6):
        perms = list(itertools.permutations(range(n)))
        types = {tuple(sorted(map(len, cycles(p)), reverse=True)) for p in perms}
        for _ in range(40):
            p = rng.choice(perms)
            m = {x: p[x] for x in rng.sample(range(n), rng.randrange(n+1))}
            for typ in types:
                expected = any(all(q[x] == y for x, y in m.items()) and
                               tuple(sorted(map(len, cycles(q)), reverse=True)) == typ for q in perms)
                assert capacity(m, n, typ) == expected
                oracle += 1
    identity_checks = 0
    for kind in ("in", "out"):
        for seed in (2026102407, 2026102408):
            values, words, deck, _ = public_packet(seed, kind=kind, alphabet=5)
            states = {}
            for name, word in words.items():
                d, trace = deck, [deck]
                for q in word:
                    d = comp(d, action(faro(83, kind), q))
                    trace.append(d)
                states[name] = trace
            b = comp(states["east5"][65], inv(states["west4"][66]))
            c = comp(states["east5"][66], inv(states["west4"][68]))
            a_q, b_q, c_q = words["west4"][66], words["west4"][67], words["east5"][65]
            h = faro(83, kind)
            t = comp(action(h, c_q), comp(inv(action(h, b_q)), inv(action(h, a_q))))
            expected = comp(states["east5"][65], comp(t, inv(states["east5"][65])))
            assert comp(c, inv(b)) == expected
            identity_checks += 83
    packet = get(DATA)["messages"]
    maps = {}
    for name, a, i, b, j, length in STRONG:
        maps[name] = dict(zip(packet[a][i:i+length], packet[b][j:j+length]))
    # C o B^-1 is defined at B(x) when x lies in both source domains.
    partial = {maps["B"][x]: maps["C"][x] for x in maps["B"].keys() & maps["C"].keys()}
    assert len(set(partial.values())) == len(partial)
    h = faro(83)
    bank, inverses = [action(h, q) for q in range(83)], [inv(action(h, q)) for q in range(83)]
    types, passing, count, total = {}, {}, 0, 0
    transcript = hashlib.sha256()
    for a in range(1, 83):
        for b in range(1, 83):
            guard()
            t = comp(bank[0], comp(inverses[b], inverses[a]))
            typ = tuple(sorted(map(len, cycles(t)), reverse=True))
            if typ not in types:
                types[typ] = capacity(partial, 83, typ)
            good = types[typ]
            total += 1
            count += good
            transcript.update(bytes([a, b, good])+bytes(t))
            if good:
                passing.setdefault(typ, [a, b])
    put("BRIDGE.json", {"status": "NOT_EXCLUDED" if count else "EXCLUDED",
        "relation": "C o B^-1 conjugate to F_c o inverse(F_b) o inverse(F_a), a=W4[67], b=W4[68], c=E5[66]",
        "partial_edges": sorted(partial.items()), "relative_cut_pairs_tested": total,
        "cycle_capacity_compatible_relative_pairs": count, "distinct_product_cycle_types": len(types),
        "compatible_cycle_types": len(passing), "transcript_sha256": transcript.hexdigest(),
        "first_passing_relative_cuts": next(iter(passing.values()), None),
        "controls": {"tiny_cycle_oracles": oracle, "physical_bridge_identity_cells": identity_checks},
        "limits": "All counts concern only a three-action cycle-type relaxation jointly derived from B/C, not full banks or common reset fits. No physical coordinate map or Eye words fitted."})
    print(json.dumps({"bridge": "PASS", "compatible": count, "tested": total, "types": len(types)}))


def predictions():
    values = get(DATA)["messages"]
    h = faro(83)
    typ = sorted(map(len, cycles(h)))
    assert (83-len(typ)) % 2 == 0
    comparisons = sum(len(v)-2 for v in values.values())
    doubles = sum(a == b for v in values.values() for a, b in zip(v[1:], v[2:]))
    assert doubles == 0
    assert all(action(h, q)[0] != 0 for q in range(83))
    maps = {name: dict(zip(values[a][i:i+length], values[b][j:j+length]))
            for name, a, i, b, j, length in STRONG}
    def complete(m, desired):
        p = list(range(83))
        for x, y in m.items():
            p[x] = y
        for x in set(m)-set(m.values()):
            y = x
            while y in m:
                y = m[y]
            p[y] = x
        assert sorted(p) == list(range(83))
        if (83-len(cycles(p))) % 2 != desired:
            a, b = sorted(set(range(83))-set(m))[:2]
            p[a], p[b] = p[b], p[a]
        assert all(p[x] == y for x, y in m.items())
        return tuple(p)
    certificates = []
    for shuffle_parity in (0, 1):
        desired = {name: (shuffle_parity*(j-i)) % 2 for name, _, i, _, j, _ in STRONG}
        completed = {name: complete(maps[name], desired[name]) for name in ("A", "B", "C", "D")}
        completed["E"] = comp(completed["C"], completed["A"])
        assert all(completed[name][x] == y for name, m in maps.items() for x, y in m.items())
        assert all((83-len(cycles(p))) % 2 == desired[name] for name, p in completed.items())
        certificates.append({"fixed_shuffle_parity": shuffle_parity, "map_parities": desired,
                             "full_map_extensions": completed, "triangle": "E=C o A exactly"})
    put("PREDICTIONS.json", {"in_faro_all_discrepancies_even": True,
        "joint_parity_completion_certificates": certificates,
        "even_parity_testable_from_existing_partial_maps": False,
        "no_double_comparisons": comparisons, "observed_adjacent_doubles": doubles,
        "no_double_prediction_matches": True, "new_heldout_prediction": False,
        "fixed_letter_cycle_lengths": typ, "known_single_letter_runs_available": False,
        "other_message_forced_label_equalities_from_joint_fit": "none established; no joint fit completed",
        "general_fixed_H_parity_only": "Both possible shuffle signs have simultaneous five-map parity extensions, including the timed A/C/E triangle. These are abstract sigma completions, not a common H, cut bank, initial deck or all-message encoder."})
    print(json.dumps({"predictions": "PASS", "known_no_doubles": comparisons, "joint_parity_patterns": 2}))


def general_build(values, n=83, alphabet=30, spans=STRONG, fixed_h=None, words=None):
    """Unknown shared permutation H, exact finite-array conjugate constraints.

    Zero read sites are allowed. No fixed-point-free condition is imposed on H;
    the observed outputs themselves prohibit their use after the first event.
    """
    z3 = z3_api()
    bits = (n-1).bit_length()
    val = lambda x: z3.BitVecVal(x, bits)
    wide = lambda x: z3.BitVecVal(x, bits+1)
    bounded = lambda x: z3.ULT(x, val(n))
    def add_mod(a, b):
        total = z3.ZeroExt(1, a)+z3.ZeroExt(1, b)
        return z3.Extract(bits-1, 0, z3.If(z3.UGE(total, wide(n)), total-wide(n), total))
    solver = z3.SolverFor("QF_AUFBV")
    if structural_conflicts(values, spans):
        solver.add(z3.BoolVal(False))
    h = z3.Array("shared_unknown_shuffle", z3.BitVecSort(bits), z3.BitVecSort(bits))
    hs = [z3.Select(h, val(q)) for q in range(n)]
    solver.add(*(bounded(x) for x in hs), z3.Distinct(*hs))
    if fixed_h is not None:
        solver.add(*(x == val(fixed_h[q]) for q, x in enumerate(hs)))
    allowed = [z3.Bool("general_cut_allowed_"+str(q)) for q in range(n)]
    solver.add(z3.PbLe([(a, 1) for a in allowed], alphabet))
    sites = [add_mod(hs[q], val((-q) % n)) for q in range(n)]
    for q in range(n):
        for r in range(q):
            solver.add(z3.Implies(z3.And(allowed[q], allowed[r]), sites[q] != sites[r]))
    nodes, paths, uf, live, joins = geometry(values, spans)
    groups = sorted({uf.find(x) for x in range(1, len(nodes))})
    cuts = {x: z3.BitVec("general_q_"+str(x), bits) for x in groups}
    for q in cuts.values():
        solver.add(bounded(q), z3.Or(*[z3.And(q == val(k), allowed[k]) for k in range(n)]))
    states = [{} for _ in nodes]
    states[0] = {c: z3.BitVec("general_initial_"+str(c), bits) for c in sorted(live[0])}
    solver.add(*(bounded(x) for x in states[0].values()), z3.Distinct(*states[0].values()))
    equations = 0
    for node in range(1, len(nodes)):
        guard()
        q, parent = cuts[uf.find(node)], nodes[node]["parent"]
        for c in sorted(live[node]):
            y = val(0) if c == nodes[node]["label"] else z3.BitVec(f"general_position_{node}_{c}", bits)
            states[node][c] = y
            solver.add(bounded(y), add_mod(states[parent][c], q) == z3.Select(h, add_mod(y, q)))
            equations += 1
    if words is not None:
        for name, path in paths.items():
            solver.add(*(cuts[uf.find(node)] == val(q) for node, q in zip(path, words[name])))
    stats = {"n": n, "events": sum(map(len, values.values())), "messages": len(values),
             "trie_nodes": len(nodes)-1, "anonymous_action_variables": len(cuts),
             "live_position_equations": equations, "shared_suffix_unions": joins,
             "shuffle_unknown": fixed_h is None, "supplied_words": words is not None,
             "alphabet_capacity": alphabet, "solver_version": z3.get_version_string(),
             "backend": "QF_AUFBV; finite shared H array, bijective on all n positions"}
    return solver, cuts, states, paths, h, stats


def general_controls():
    n, alphabet = 3, 2
    span = [("toy_joint", "left", 2, "right", 2, 2)]
    possible = set()
    physical = 0
    for h in itertools.permutations(range(n)):
        actions = [action(h, q) for q in range(n)]
        for bank_size in (1, 2):
            for bank in itertools.combinations(range(n), bank_size):
                if len({actions[q][0] for q in bank}) != len(bank):
                    continue
                for word in itertools.product(bank, repeat=4):
                    a, b, c, d = word
                    for deck in itertools.permutations(range(n)):
                        physical += 1
                        first = comp(deck, actions[a])
                        left = comp(first, actions[b])
                        right = comp(first, actions[c])
                        possible.add(((first[0], left[0], comp(left, actions[d])[0]),
                                      (first[0], right[0], comp(right, actions[d])[0])))
    sat_count = 0
    for tail in itertools.product(range(n), repeat=4):
        guard()
        packet = ((0, tail[0], tail[1]), (0, tail[2], tail[3]))
        s, *_ = general_build({"left": list(packet[0]), "right": list(packet[1])},
                             n=n, alphabet=alphabet, spans=span)
        answer = str(s.check())
        assert answer in ("sat", "unsat"), answer
        assert (answer == "sat") == (packet in possible), (packet, answer, packet in possible)
        sat_count += answer == "sat"
    rows = []
    rng = random.Random(2026102472)
    for seed in (2026102409, 2026102410):
        while True:
            h = tuple(rng.sample(range(83), 83))
            if len({action(h, q)[0] for q in range(83)}-{0}) >= 5:
                break
        values, words, deck, bank = public_packet(seed, alphabet=5, shuffle=h)
        events = 0
        for name, seq in values.items():
            literal = list(deck)
            for c, q in zip(seq, words[name]):
                cut = literal[-q:]+literal[:-q] if q else literal[:]
                shuffled = [cut[x] for x in h]
                literal = shuffled[q:]+shuffled[:q]
                assert literal[0] == c
                events += 1
        s, _, _, _, _, stats = general_build(values, fixed_h=h, words=words)
        row = {"seed": seed, "literal_events": events, "public_shuffle_sha256": hashlib.sha256(bytes(h)).hexdigest(),
               "public_cut_bank": bank, "encoding": stats, **check(s, 20)}
        rows.append(row)
    put("GENERAL_CONTROLS.json", {"status": "PASS" if all(r["verdict"] == "sat" for r in rows) else "CAPABILITY_UNKNOWN",
        "tiny_joint_packets": 81, "tiny_sat": sat_count, "tiny_unsat": 81-sat_count,
        "tiny_physical_keys_enumerated": physical, "full83_public_cases": rows,
        "limits": "Exact tiny unknown-H/action/deck oracle. Full83 controls supply public H and words, validating common-shuffle equations; no free83 key recovery capability or original-key gate credit."})
    print(json.dumps({"general_controls": "DONE", "tiny_sat": sat_count, "full_verdicts": [r["verdict"] for r in rows]}))


def general_target():
    control = get(OUT / "GENERAL_WITNESS_CONTROLS.json")
    assert control["status"] == "PASS"
    s, _, _, _, _, stats = general_build(target_geometry())
    p = OUT / "generated/target_general_strong.smt2"
    p.write_text(s.to_smt2(), encoding="utf-8", newline="\n")
    row = {"encoding": stats, "input": digest(DATA), "formula": {"path": p.relative_to(ROOT).as_posix(), **digest(p)},
           **check(s, 90), "assignment_count": "unknown unless exhaustive enumeration completes",
           "no_target_model_extracted": True, "scope": "Exact general cut-conjugate family on420 outputs and all5 suffixes, common reset, injective read sites; no fixed-point-free condition on H."}
    put("TARGET_GENERAL_STRONG.json", row)
    print(json.dumps({"general_target": row["verdict"], "stats": stats}))


def general_witness_controls():
    assert get(OUT / "GENERAL_CONTROLS.json")["tiny_joint_packets"] == 81
    rng = random.Random(2026102472)
    rows = []
    for seed in (2026102409, 2026102410):
        while True:
            h = tuple(rng.sample(range(83), 83))
            if len({action(h, q)[0] for q in range(83)}-{0}) >= 5:
                break
        values, words, deck, bank = public_packet(seed, alphabet=5, shuffle=h)
        s, _, states, paths, _, stats = general_build(values, fixed_h=h, words=words)
        z3 = z3_api()
        for c, variable in states[0].items():
            s.add(variable == z3.BitVecVal(inv(deck)[c], 7))
        # Ground all public live coordinates from an independent literal trace.
        # This tests every83-position formula cell without claiming free-key recovery.
        cells, events = 0, 0
        for name, path in paths.items():
            literal = list(deck)
            for node, c, q in zip(path, values[name], words[name]):
                cut = literal[-q:]+literal[:-q] if q else literal[:]
                shuffled = [cut[x] for x in h]
                literal = shuffled[q:]+shuffled[:q]
                assert literal[0] == c
                positions = inv(literal)
                for label, variable in states[node].items():
                    s.add(variable == z3.BitVecVal(positions[label], 7))
                    cells += 1
                events += 1
        row = {"seed": seed, "literal_events": events, "literal_live_cell_checks": cells,
               "encoding": stats, "full_public_assignment_supplied": True, **check(s, 10)}
        assert row["verdict"] == "sat", row
        rows.append(row)
    put("GENERAL_WITNESS_CONTROLS.json", {"status": "PASS", "cases": rows,
        "unknown_parameter_correctness": "All81 tiny joint packets previously match exhaustive unknown-H/deck/action search, including21 SAT cases.",
        "capability": "The83-position controls with supplied H/words but unknown initial decks capped at20s. These ground public witness checks validate all finite-array cells; no83-position free recovery capability or original-key gate credit is claimed."})
    print(json.dumps({"general_witness_controls": "PASS", "events": sum(r["literal_events"] for r in rows)}))


def manifest():
    record = DEPS / "z3_solver-4.15.4.0.dist-info/RECORD"
    files = []
    with record.open(encoding="utf-8", newline="") as f:
        for row in csv.reader(f):
            guard()
            p = (DEPS / row[0]).resolve()
            if p.is_relative_to(DEPS.resolve()) and p.is_file():
                files.append({"path": p.relative_to(DEPS).as_posix(), **digest(p)})
    put("DEPENDENCIES.json", {"package": "z3-solver", "version": "4.15.4.0",
        "runtime_version": z3_api().get_version_string(), "python": sys.version,
        "installed_root": DEPS.relative_to(ROOT).as_posix(), "files": files,
        "total_bytes": sum(r["bytes"] for r in files),
        "install": "python -m pip install --target results/infaro_joint_test_20261024/generated/deps z3-solver==4.15.4.0 --disable-pip-version-check --retries 0 --timeout 20",
        "access": "Anonymous public PyPI wheel. Default child socket access failed; approved shell execution installed successfully. No login or persistent system installation."})
    generated = []
    for name in ("encoding_forward_v1.py", "encoding_backward_v2.py", "encoding_backward_v3.py",
                 "target_in_strong.smt2", "target_general_strong.smt2"):
        p = OUT / "generated" / name
        generated.append({"path": p.relative_to(ROOT).as_posix(), **digest(p)})
    put("GENERATED_MANIFEST.json", {"files": generated,
        "total_bytes": sum(r["bytes"] for r in generated),
        "source": digest(Path(__file__).resolve()),
        "reproduction": "Archived run commands and immutable verdicts are in RUNS.jsonl. The script's original absolute UTC guard intentionally refuses later research runs and differing receipts. New owner authorization must establish a new deadline/output directory before re-solving. The stdlib-only verifier remains read-only and can verify the compact algebra certificate without Z3.",
        "verify_command": "python scripts/verify_infaro_joint_20261024.py",
        "in_faro_formula_regeneration": "The current build(target_geometry(),n=83,alphabet=30,kind='in') and s.to_smt2() are the executed target formulation; target entry never calls model().",
        "general_formula_regeneration": "general_build(target_geometry()) then s.to_smt2(); target entry never calls model().",
        "public_packet_regeneration": "public_packet(seed, alphabet=5) with seeds2026102401/02 (83-position word controls) and public_packet(seed,n=5,alphabet=3) with seeds2026102405/06 (free small-deck controls). General controls use Random(2026102472) shuffles, seeds2026102409/10; exact loop in script.",
        "not_committed": "Ignored formulas, dependencies and intermediate source copies; no target deck, cuts, plaintext, decoder or model was extracted or written."})
    print(json.dumps({"manifest": "PASS", "dependency_files": len(files), "generated": len(generated)}))


def target(kind="in", all_nine=False):
    # Never call model(), evaluate cuts, or print a target action/deck assignment.
    assert get(OUT / "CONTROLS.json")["status"] == "PASS"
    assert get(OUT / "JOINT_CONTROLS_V4.json")["status"] == "PASS"
    assert get(OUT / "PUBLIC_TINY_FULL_GEOMETRY.json")["status"] == "PASS"
    public = get(OUT / f"PUBLIC_{kind.upper()}_WORDS_V4.json")
    assert all(r["verdict"] == "sat" for r in public["cases"])
    values = target_geometry(all_nine)
    t = time.monotonic()
    s, _, _, _, stats = build(values, alphabet=30, kind=kind)
    build_seconds = time.monotonic()-t
    # Keep the exact formula ignored; compact hash makes it reviewable/regenerable.
    p = OUT / f"generated/target_{kind}_{'nine' if all_nine else 'strong'}.smt2"
    p.write_text(s.to_smt2(), encoding="utf-8", newline="\n")
    row = {"scope": "all_nine" if all_nine else "five strong-passage messages through passage endpoints",
           "input": digest(DATA), "encoding": stats, "build_wall_seconds": build_seconds,
           "formula": {"path": p.relative_to(ROOT).as_posix(), **digest(p)},
           **check(s, min(LOCAL-15, 300)),
           "assignment_count": "unknown unless exhaustive enumeration completes; this run only decides existence",
           "no_target_model_extracted": True,
           "warning": "UNSAT excludes only the exact stated framing and shared-suffix premise; UNKNOWN excludes nothing; SAT would be a necessary-condition witness, not language."}
    put(f"TARGET_{kind.upper()}_{'NINE' if all_nine else 'STRONG'}.json", row)
    print(json.dumps({"target": kind, "verdict": row["verdict"], "stats": stats}))


def field_reduce(rows, variables, p=83):
    """RREF with full row-operation witnesses, homogeneous exact arithmetic."""
    matrix = [r[:] for r in rows]
    cert = [{i: 1} for i in range(len(rows))]
    pivot, rank = [], 0
    for col in range(variables):
        guard()
        r = next((i for i in range(rank, len(matrix)) if matrix[i][col] % p), None)
        if r is None:
            continue
        matrix[rank], matrix[r] = matrix[r], matrix[rank]
        cert[rank], cert[r] = cert[r], cert[rank]
        scale = pow(matrix[rank][col], -1, p)
        matrix[rank] = [(x*scale) % p for x in matrix[rank]]
        cert[rank] = {i: (x*scale) % p for i, x in cert[rank].items()}
        for i in range(len(matrix)):
            if i != rank and matrix[i][col]:
                a = matrix[i][col]
                matrix[i] = [(x-a*y) % p for x, y in zip(matrix[i], matrix[rank])]
                combined = dict(cert[i])
                for j, x in cert[rank].items():
                    combined[j] = (combined.get(j, 0)-a*x) % p
                cert[i] = {j: x for j, x in combined.items() if x}
        pivot.append(col)
        rank += 1
    return matrix[:rank], cert[:rank], pivot


def out_linear():
    # The specified odd out-faro is exactly multiplication by inverse(2).
    assert faro(83, "out") == tuple((42*x) % 83 for x in range(83))
    packet = get(DATA)["messages"]
    rows, sources = [], []
    for k, (name, a, i, b, j, length) in enumerate(STRONG):
        slope = pow(42, j-i, 83)
        arrows = sorted(set(zip(packet[a][i:i+length], packet[b][j:j+length])))
        for x, y in arrows:
            row = [0]*88
            row[y] += 1
            row[x] -= slope
            row[83+k] -= 1
            rows.append([x % 83 for x in row])
            sources.append({"map": name, "source": x, "target": y, "slope": slope})
    reduced, cert, pivots = field_reduce(rows, 88)
    free = [i for i in range(88) if i not in pivots]
    def expression(col):
        if col in free:
            return {col: 1}
        r = pivots.index(col)
        return {x: (-reduced[r][x]) % 83 for x in free if reduced[r][x]}
    collision = next(((x, y) for x in range(83) for y in range(x+1, 83)
                      if expression(x) == expression(y)), None)
    result = {"status": "EXCLUDED" if collision else "NOT_EXCLUDED", "equations": len(rows),
              "rank": len(pivots), "variables": 88, "free_variables": len(free),
              "proof": "Odd83 out-faro H(x)=42*x; F_q(x)=42*x+41*q. Every length-t action word has slope 42^t. In one initial-label coordinate x_c, each anchor map obeys x_y=42^(j-i)*x_x+b_map. All x_c must be distinct.",
              "scope": "Conditional on the five shared suffixes, common reset and post-update fixed-slot framing. Cut-bank capacity is relaxed entirely; a contradiction excludes every alphabet size.",
              "no_coordinate_assignment_fitted": True}
    if collision:
        x, y = collision
        # Express e_x-e_y as a linear combination of original arrow equations.
        combination = defaultdict(int)
        for col, sign in ((x, 1), (y, -1)):
            if col in pivots:
                for r, scale in cert[pivots.index(col)].items():
                    combination[r] = (combination[r]+sign*scale) % 83
        combination = {r: a for r, a in combination.items() if a}
        total = [sum(a*rows[r][c] for r, a in combination.items()) % 83 for c in range(88)]
        wanted = [0]*88
        wanted[x], wanted[y] = 1, 82
        assert total == wanted
        result["forced_collision"] = [x, y]
        result["certificate"] = [{"coefficient_mod83": a, "equation": sources[r]} for r, a in sorted(combination.items())]
        result["certificate_verified"] = True
        result["surviving_shared_assignments"] = 0
    put("OUTFARO_LINEAR.json", result)
    print(json.dumps({"out_linear": result["status"], "collision": collision, "rank": len(pivots)}))


def main():
    global LOCAL
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mode", choices=["controls", "joint_controls", "public_tiny_geometry", "public_words", "public_free", "target", "out_linear", "out_controls", "bridge", "predictions", "general_controls", "general_witness_controls", "general_target", "manifest"])
    ap.add_argument("--kind", choices=["in", "out"], default="in")
    ap.add_argument("--all-nine", action="store_true")
    ap.add_argument("--timeout", type=float, default=120)
    ap.add_argument("--child", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args()
    LOCAL = args.timeout
    guard()
    if not args.child:
        executed_source = digest(Path(__file__).resolve())
        started = datetime.now(timezone.utc).isoformat()
        command = [sys.executable, str(Path(__file__).resolve()), args.mode,
                   "--kind", args.kind, "--timeout", str(args.timeout), "--child"]
        if args.all_nine:
            command.append("--all-nine")
        seconds = min(args.timeout, (DEADLINE-datetime.now(timezone.utc)).total_seconds())
        try:
            process = subprocess.run(command, timeout=seconds, cwd=ROOT, check=False)
            code = process.returncode
        except subprocess.TimeoutExpired:
            code = 124
        row = {"mode": args.mode, "kind": args.kind, "all_nine": args.all_nine,
               "start_utc": started, "end_utc": datetime.now(timezone.utc).isoformat(),
               "timeout_seconds": seconds, "wall_seconds": time.monotonic()-START,
               "exit_code": code, "absolute_deadline_utc": DEADLINE.isoformat(),
               "source": executed_source}
        with (OUT / "RUNS.jsonl").open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(row, sort_keys=True)+"\n")
        raise SystemExit(code)
    if args.mode == "controls":
        controls()
    elif args.mode == "joint_controls":
        joint_controls()
    elif args.mode == "public_tiny_geometry":
        public_tiny_geometry()
    elif args.mode in ("public_words", "public_free"):
        public_controls(args.kind, args.mode == "public_free")
    elif args.mode == "target":
        target(args.kind, args.all_nine)
    elif args.mode == "out_linear":
        out_linear()
    elif args.mode == "out_controls":
        out_controls()
    elif args.mode == "bridge":
        bridge()
    elif args.mode == "predictions":
        predictions()
    elif args.mode == "general_controls":
        general_controls()
    elif args.mode == "general_target":
        general_target()
    elif args.mode == "general_witness_controls":
        general_witness_controls()
    elif args.mode == "manifest":
        manifest()


if __name__ == "__main__":
    main()
