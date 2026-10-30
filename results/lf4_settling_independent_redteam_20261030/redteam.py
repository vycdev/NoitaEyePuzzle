#!/usr/bin/env python3
"""Independent LF4 physical/automata reconstruction. Standard library, serial.

No producer module or carrier is imported. Construction uses face locations;
semantic consumption uses decks. Uniform witnesses use forward partial maps,
never backward-distance arrays. Only the optional post-seal comparator reads
producer files, and then only paths authorized in its supplied exact allowlist.
"""
import os
for _pool in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
              "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_pool] = "1"
import argparse
import copy
import hashlib
import itertools as it
import json
from pathlib import Path
import sys
import time
from collections import deque
from datetime import datetime, timezone

sys.setrecursionlimit(100000)
BASE = Path(__file__).resolve().parent
CELLS = ((6, 2), (6, 3), (7, 2))
CAPS = dict(vertices=1_000_000, products=2_000_000, storage=1 << 30,
            phase_seconds=1200, task_seconds=14400, delivery_seconds=1200)
START = "2026-10-30T02:34:36+00:00"


def utc():
    return datetime.now(timezone.utc).isoformat()


def elapsed():
    return (datetime.now(timezone.utc) - datetime.fromisoformat(START)).total_seconds()


def check_clock(stage, delivery=False):
    left = CAPS["task_seconds"] - elapsed()
    if left < (0 if delivery else CAPS["delivery_seconds"]):
        raise TimeoutError(f"task deadline/reserve at {stage}: {left:.3f}s left")
    print(json.dumps(dict(stage=stage, utc=utc(), elapsed=elapsed(), left=left)), flush=True)


def blob(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(blob(value))


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest(root):
    return {str(p.relative_to(root)): dict(bytes=p.stat().st_size, sha256=sha(p))
            for p in sorted(root.rglob("*")) if p.is_file()}


def owned_size():
    return sum(p.stat().st_size for p in (BASE / "generated").rglob("*") if p.is_file())


def checkpoint(stage, value):
    write(BASE / "generated" / "checkpoints" / (stage + ".json"),
          dict(stage=stage, utc=utc(), elapsed_seconds=elapsed(), result=value))
    if owned_size() > CAPS["storage"]:
        raise RuntimeError("owned generated storage cap")


def inv(p):
    q = [0] * len(p)
    for x, y in enumerate(p):
        q[y] = x
    return tuple(q)


def location_actions(n, a):
    # Explicitly compose S with its canceled pair, then invert the complete pull.
    s = list(range(n))
    for j in range(a):
        s[j], s[j+a] = s[j+a], s[j]
    result = []
    for letter in range(a):
        u = s[:]
        j = (letter + 1) % a
        u[j], u[j+a] = u[j+a], u[j]
        result.append(inv(u))
    return tuple(result)


def deck_action(deck, letter, a):
    # Direct site swaps, independently written; no S pass after this operation.
    d = list(deck)
    for j in range(a):
        if j != (letter + 1) % a:
            d[j], d[j+a] = d[j+a], d[j]
    return tuple(d)


def loc_step(state, letter, n, a, actions=None):
    loc, history, previous = state
    guard = loc[previous] if previous >= 0 else -1
    site = (sum(history) - letter) % a
    # Look through the temporary site transposition without altering persistence.
    original_site = a if guard == site else site
    face = loc.index(original_site)
    pull_inverse = (actions or location_actions(n, a))[letter]
    new_loc = tuple(pull_inverse[x] for x in loc)
    return (new_loc, (history + (letter,))[-3:], face), face


def deck_step(state, letter, n, a, actions=None):
    deck, history, previous = state
    temporary = list(deck)
    if previous >= 0:
        psite = temporary.index(previous)
        if psite < a:
            temporary[psite], temporary[a] = temporary[a], temporary[psite]
    face = temporary[(sum(history) - letter) % a]
    # Persistent action is applied to the original, restored deck.
    if actions is None:
        moved = deck_action(deck, letter, a)
    else:
        moved = tuple(deck[x] for x in actions[letter])
    return (moved, (history + (letter,))[-3:], face), face


def decode_loc(state, face, n, a):
    loc, history, previous = state
    site = loc[face]
    if previous >= 0 and loc[previous] < a:
        psite = loc[previous]
        if site == psite:
            site = a
        elif site == a:
            site = psite
    if site >= a:
        return None
    return (sum(history) - site) % a


def to_deck(state):
    loc, h, p = state
    return inv(loc), h, p


def frozen(value):
    if isinstance(value, list):
        return tuple(frozen(v) for v in value)
    return value


def reset(n):
    return tuple(range(n)), (), -1


def prefix_loc(word, n, a):
    state = reset(n)
    for letter in word:
        state, _ = loc_step(state, letter, n, a)
    return state


def roots_loc(n, a):
    words = list(it.product(range(a), repeat=2))
    return [(prefix_loc(x, n, a), prefix_loc(y, n, a)) for x in words for y in words]


def roots_deck(n, a):
    states = []
    for word in it.product(range(a), repeat=2):
        state = reset(n)
        for letter in word:
            state, _ = deck_step(state, letter, n, a)
        states.append(state)
    return [(x, y) for x in states for y in states]


def compatible(pair):
    (d, h, p), (e, k, q) = pair
    if h != k:
        return False
    if p == -1 or q == -1:
        return p == q
    return e[d.index(p)] == q


def sigma(pair):
    d, e = pair[0][0], pair[1][0]
    return tuple(e[d.index(face)] for face in range(len(d)))


def physical_controls():
    totals = dict(common_word_nodes=0, paired_edges=0, prefix_steps=0,
                  short_history_edges=0, active_selected_guard=0,
                  inverse_decodings=0, noncommuting_steps=0)
    for n, a in CELLS:
        actions = location_actions(n, a)
        for word in it.product(range(a), repeat=2):
            l = d = reset(n)
            for letter in word:
                lnext, x = loc_step(l, letter, n, a, actions)
                dnext, y = deck_step(d, letter, n, a)
                assert to_deck(lnext) == dnext and x == y
                assert decode_loc(l, x, n, a) == letter
                assert x != l[2]
                totals["prefix_steps"] += 1
                l, d = lnext, dnext
        # Every root/common word of lengths 0..6, with every path edge checked.
        for pair in roots_loc(n, a):
            def visit(lp, dp, depth):
                totals["common_word_nodes"] += 1
                assert tuple(map(to_deck, lp)) == dp
                if depth == 6:
                    return
                for letter in range(a):
                    nl, nd = [], []
                    for l, d in zip(lp, dp):
                        ll, x = loc_step(l, letter, n, a, actions)
                        dd, y = deck_step(d, letter, n, a)
                        assert x == y and to_deck(ll) == dd
                        assert decode_loc(l, x, n, a) == letter and x != l[2]
                        assert tuple(inv(actions[letter])[v] for v in ll[0]) == l[0]
                        totals["inverse_decodings"] += 1
                        nl.append(ll)
                        nd.append(dd)
                    totals["paired_edges"] += 1
                    visit(tuple(nl), tuple(nd), depth + 1)
            visit(pair, tuple(map(to_deck, pair)), 0)
        # Absence/presence, ordered short histories, and all prior face sites.
        for hlen in range(4):
            for h in it.product(range(a), repeat=hlen):
                for previous in range(-1, n):
                    l = (tuple(range(n)), h, previous)
                    for letter in range(a):
                        ll, x = loc_step(l, letter, n, a)
                        dd, y = deck_step(to_deck(l), letter, n, a)
                        assert x == y and to_deck(ll) == dd
                        assert decode_loc(l, x, n, a) == letter
                        assert x != previous
                        totals["short_history_edges"] += 1
                        if previous == (sum(h)-letter) % a:
                            assert x == a
                            totals["active_selected_guard"] += 1
        # Inverse decodes exactly A outputs; each illegal emitted face rejected.
        for p in range(-1, n):
            st = (tuple(range(n)), (0,), p)
            assert sum(decode_loc(st, x, n, a) is not None for x in range(n)) == a
        # C includes absence iff both absent, plus ordered history including length.
        z = reset(n)
        assert compatible((z, z))
        assert not compatible((z, (z[0], (), 0)))
        assert not compatible(((z[0], (0,), -1), (z[0], (0, 0), -1)))
        assert not compatible(((z[0], (0, 1), -1), (z[0], (1, 0), -1)))
    # A directed 3-cycle and a transposition: non-involution/noncommuting control.
    n, a = 6, 2
    pull = ((1, 2, 0, 3, 4, 5), (1, 0, 2, 3, 4, 5))
    inverse_actions = tuple(map(inv, pull))
    l = d = reset(n)
    wrong_orientation_detected = False
    for letter in (0, 1, 0, 0, 1, 0):
        ll, x = loc_step(l, letter, n, a, inverse_actions)
        dd, y = deck_step(d, letter, n, a, pull)
        assert x == y and to_deck(ll) == dd
        wrong = tuple(pull[letter][site] for site in l[0])
        wrong_orientation_detected |= wrong != ll[0]
        totals["noncommuting_steps"] += 1
        l, d = ll, dd
    assert wrong_orientation_detected
    assert tuple(pull[0][pull[1][j]] for j in range(n)) != tuple(pull[1][pull[0][j]] for j in range(n))
    totals["wrong_action_orientation_detected"] = True
    # Noncommuting covariance must hold with arbitrary initial deck relabelling.
    left = reset(n)
    right = ((2, 4, 0, 5, 1, 3), (), -1)
    old_sigma = sigma((left, right))
    for letter in (0, 1, 1, 0, 1):
        left, x = deck_step(left, letter, n, a, pull)
        right, y = deck_step(right, letter, n, a, pull)
        assert compatible((left, right)) and y == old_sigma[x]
        assert sigma((left, right)) == old_sigma
    return totals


def build_literal(n, a, expanded_cap=None, deck_engine=False):
    began = time.monotonic()
    initial = roots_deck(n, a) if deck_engine else roots_loc(n, a)
    states, indices, roots, parents = [], {}, [], []
    def add(s, parent):
        if s not in indices:
            if len(states) >= CAPS["vertices"]:
                raise OverflowError("literal vertex cap")
            indices[s] = len(states)
            states.append(s)
            parents.append(parent)
        return indices[s]
    for s in initial:
        roots.append(add(s, None))
    edges = []
    expanded = 0
    stopped = None
    actions = location_actions(n, a)
    while expanded < len(states):
        if time.monotonic() - began >= CAPS["phase_seconds"]:
            stopped = "phase_seconds"
            break
        if expanded_cap is not None and expanded >= expanded_cap:
            stopped = "expanded_pilot_cap"
            break
        pair = states[expanded]
        for letter in range(a):
            next_pair, outs = [], []
            for arm in pair:
                nxt, output = (deck_step(arm, letter, n, a) if deck_engine
                               else loc_step(arm, letter, n, a, actions))
                next_pair.append(nxt)
                outs.append(output)
            try:
                target = add(tuple(next_pair), (expanded, letter))
            except OverflowError:
                stopped = "vertices"
                break
            edges.append([expanded, letter, target, *outs])
        if stopped == "vertices":
            break
        expanded += 1
    physical = states if deck_engine else [tuple(map(to_deck, pair)) for pair in states]
    return dict(kind="literal", N=n, A=a, states=physical, roots=roots,
                edges=edges, parents=parents, expanded=expanded,
                status="COMPLETE" if stopped is None else "CAPPED", stop=stopped)


def fixtures():
    # Edges are (source,input,target,left,right); all have alphabet size two.
    def make(name, c, rows):
        edges = [[v, a, *edge] for v, row in enumerate(rows) for a, edge in enumerate(row)]
        return dict(kind="artificial", name=name, N=2, A=2,
                    states=list(range(len(rows))), roots=[0], C=c, edges=edges,
                    expanded=len(rows), status="COMPLETE", stop=None)
    return [
        make("absorbing_compatible", [False, True],
             [[(1, 0, 1), (1, 1, 0)], [(1, 0, 1), (1, 1, 0)]]),
        make("non_C_compatible_cycle", [False],
             [[(0, 0, 1), (0, 1, 0)]]),
        make("recurrent_conflict", [False],
             [[(0, 0, 0), (0, 0, 1)]]),
        make("delayed_conflicting_exit", [False, False, True],
             [[(0, 0, 0), (1, 0, 0)], [(2, 0, 1), (2, 0, 1)],
              [(2, 0, 1), (2, 1, 0)]]),
        make("finite_positive_bound", [False, False, True],
             [[(1, 0, 0), (1, 0, 0)], [(2, 0, 1), (2, 0, 1)],
              [(2, 0, 1), (2, 1, 0)]]),
    ]


def rows(g):
    adj = [[] for _ in g["states"]]
    for edge in g["edges"]:
        adj[edge[0]].append(edge)
    for row in adj:
        row.sort(key=lambda e: e[1])
    return adj


def c_flags(g):
    return ([compatible(frozen(s)) for s in g["states"]] if g["kind"] == "literal"
            else g["C"])


def kosaraju(adj, allowed=None):
    allowed = set(range(len(adj))) if allowed is None else set(allowed)
    rev = [[] for _ in adj]
    for v in allowed:
        for e in adj[v]:
            if e[2] in allowed:
                rev[e[2]].append(v)
    seen, order = set(), []
    for start in sorted(allowed):
        if start in seen:
            continue
        stack = [(start, False)]
        while stack:
            v, finish = stack.pop()
            if finish:
                order.append(v)
            elif v not in seen:
                seen.add(v)
                stack.append((v, True))
                stack.extend((e[2], False) for e in reversed(adj[v])
                             if e[2] in allowed and e[2] not in seen)
    seen, components = set(), []
    for start in reversed(order):
        if start in seen:
            continue
        comp, todo = [], [start]
        seen.add(start)
        while todo:
            v = todo.pop()
            comp.append(v)
            for u in rev[v]:
                if u not in seen:
                    seen.add(u)
                    todo.append(u)
        components.append(sorted(comp))
    return sorted(components)


def tarjan(adj):
    number, low, stack, on, out = {}, {}, [], set(), []
    def dfs(v):
        number[v] = low[v] = len(number)
        stack.append(v)
        on.add(v)
        for e in adj[v]:
            u = e[2]
            if u not in number:
                dfs(u)
                low[v] = min(low[v], low[u])
            elif u in on:
                low[v] = min(low[v], number[u])
        if low[v] == number[v]:
            comp = []
            while True:
                u = stack.pop()
                on.remove(u)
                comp.append(u)
                if u == v:
                    break
            out.append(sorted(comp))
    for v in range(len(adj)):
        if v not in number:
            dfs(v)
    return sorted(out)


def cyclic(comp, adj):
    return len(comp) > 1 or any(e[2] == comp[0] for e in adj[comp[0]])


def shortest(adj, starts, target, allowed=None):
    allowed = set(range(len(adj))) if allowed is None else set(allowed)
    prev = {s: None for s in starts if s in allowed}
    queue = deque(prev)
    while queue:
        v = queue.popleft()
        if v == target:
            path = []
            while prev[v] is not None:
                parent, letter = prev[v]
                path.append(letter)
                v = parent
            return v, list(reversed(path))
        for e in adj[v]:
            if e[2] in allowed and e[2] not in prev:
                prev[e[2]] = (v, e[1])
                queue.append(e[2])
    raise ValueError("path not found")


def loop_at(adj, entry, comp):
    allowed = set(comp)
    for e in adj[entry]:
        if e[2] in allowed:
            _, back = shortest(adj, [e[2]], entry, allowed)
            return [e[1]] + back
    raise ValueError("no cycle")


def lasso(adj, roots, comp, entry=None):
    entry = min(comp) if entry is None else entry
    root, stem = shortest(adj, roots, entry)
    return dict(root=root, stem=stem, entry=entry, cycle=loop_at(adj, entry, comp))


def add_arrow(mapping, x, y):
    if mapping[x] >= 0 and mapping[x] != y:
        return None
    if y in mapping and mapping[x] != y:
        return None
    result = list(mapping)
    result[x] = y
    return tuple(result)


def injection(edges, n):
    mapping = (-1,) * n
    first = []
    for e in edges:
        nxt = add_arrow(mapping, e[3], e[4])
        if nxt is None:
            conflict = next(old for old in first
                            if (old[3] == e[3]) != (old[4] == e[4]))
            return None, (conflict, e)
        mapping = nxt
        first.append(e)
    return list(mapping), None


def map_product(adj, entry, n, budget):
    """Forward (literal vertex, entire partial injection) BFS; return conflict word."""
    if len(budget) == 1:
        budget.append(time.monotonic())
    began = budget[1]  # aggregate phase clock across all entries in this cell
    start = (entry, (-1,) * n)
    prev = {start: None}
    queue = deque([start])
    while queue:
        if budget[0] >= CAPS["products"] or time.monotonic() - began >= CAPS["phase_seconds"]:
            raise TimeoutError("forward partial-bijection product cap")
        v, mapping = node = queue.popleft()
        budget[0] += 1
        for e in adj[v]:
            nxt = add_arrow(mapping, e[3], e[4])
            if nxt is None:
                word = [e[1]]
                while prev[node] is not None:
                    parent, letter = prev[node]
                    word.append(letter)
                    node = parent
                return list(reversed(word)), len(prev)
            child = (e[2], nxt)
            if child not in prev:
                prev[child] = (node, e[1])
                queue.append(child)
    return None, len(prev)


def viable_permutation_bad(adj, n):
    """Independent exhaustive product: viable FULL permutations encoded as a mask."""
    permutations = list(it.permutations(range(n)))
    all_mask = (1 << len(permutations)) - 1
    filters = {(x, y): sum(1 << i for i, p in enumerate(permutations) if p[x] == y)
               for x in range(n) for y in range(n)}
    bad, counts = [], []
    for entry in range(len(adj)):
        seen = {(entry, all_mask)}
        todo = [(entry, all_mask)]
        conflict = False
        while todo and not conflict:
            v, mask = todo.pop()
            for e in adj[v]:
                child_mask = mask & filters[e[3], e[4]]
                if child_mask == 0:
                    conflict = True
                    break
                child = (e[2], child_mask)
                if child not in seen:
                    seen.add(child)
                    todo.append(child)
        bad.append(conflict)
        counts.append(len(seen))
    return bad, sum(counts)


def dag_rank(adj, active):
    ranks, visiting = {}, set()
    def rank(v):
        if v in ranks:
            return ranks[v]
        if not active[v]:
            ranks[v] = 0
            return 0
        if v in visiting:
            raise ValueError("rank cycle")
        visiting.add(v)
        ranks[v] = 1 + max(rank(e[2]) for e in adj[v])
        visiting.remove(v)
        return ranks[v]
    return [rank(v) for v in range(len(adj))]


def certificates(g):
    if g["status"] != "COMPLETE":
        return dict(status="CAPPED", C_entrance="UNKNOWN", eventual="UNKNOWN", uniform="UNKNOWN")
    adj, n = rows(g), g["N"]
    flags = c_flags(g)
    components = kosaraju(adj)
    c_cycles = [c for c in kosaraju(adj, [v for v in range(len(adj)) if not flags[v]])
                if cyclic(c, adj)]
    cert = dict(status="COMPLETE", components=components, cyclic_maps=[],
                C_entrance=not bool(c_cycles), eventual=True, uniform=None)
    if c_cycles:
        cert["C_lasso"] = lasso(adj, g["roots"], c_cycles[0])
    else:
        ranks = dag_rank(adj, [not v for v in flags])
        cert["C_ranks"] = ranks
        cert["C_bound"] = max(ranks[r] for r in g["roots"])
    for comp in components:
        if not cyclic(comp, adj):
            continue
        inside = set(comp)
        internal = [e for v in comp for e in adj[v] if e[2] in inside]
        mapping, conflict = injection(internal, n)
        cert["cyclic_maps"].append(dict(component=comp, mapping=mapping))
        if conflict and cert["eventual"]:
            cert["eventual"] = False
            e, f = conflict
            root, stem = shortest(adj, g["roots"], e[0])
            _, middle = shortest(adj, [e[2]], f[0], inside)
            _, end = shortest(adj, [f[2]], e[0], inside)
            cert["eventual_lasso"] = dict(root=root, entry=e[0], stem=stem,
                                          cycle=[e[1]] + middle + [f[1]] + end)
    budget = [0]
    # One entry per cyclic SCC suffices: badness is backward closed, so every
    # state in that SCC can reach a conflicting exit whenever one state can.
    candidates = [c for c in components if cyclic(c, adj)]
    candidates.sort(key=lambda c: (all(flags[v] for v in c), min(c)))
    try:
        for comp in candidates:
            entry = min(comp)
            if flags[entry]:
                continue  # semantic C closure/covariance proves all continuations safe
            word, _ = map_product(adj, entry, n, budget)
            if word is not None:
                cert["uniform"] = False
                cert["uniform_lasso"] = lasso(adj, g["roots"], comp, entry)
                cert["uniform_exit"] = word
                break
        if cert["uniform"] is None:
            bad = []
            for v in range(len(adj)):
                word, _ = map_product(adj, v, n, budget)
                bad.append(word is not None)
            ranks = dag_rank(adj, bad)
            cert.update(uniform=True, bad=bad, uniform_ranks=ranks,
                        uniform_bound=max(ranks[r] for r in g["roots"]))
    except TimeoutError as exc:
        cert.update(uniform="UNKNOWN", uniform_stop=str(exc))
    cert["product_expansions"] = budget[0]
    return cert


def replay(g, entry, word, physical=False):
    adj = rows(g)
    v, arrows, states = entry, [], [entry]
    for letter in word:
        e = adj[v][letter]
        assert e[1] == letter
        if physical and g["kind"] == "literal":
            pair = frozen(g["states"][v])
            actual, output = [], []
            for arm in pair:
                nxt, x = deck_step(arm, letter, g["N"], g["A"])
                actual.append(nxt)
                output.append(x)
            assert tuple(actual) == frozen(g["states"][e[2]])
            assert output == e[3:]
        arrows.append(e[3:])
        v = e[2]
        states.append(v)
    return v, arrows, states


def validate_lasso(g, witness, non_c=False, conflicting_cycle=False):
    assert set(witness) == {"root", "stem", "entry", "cycle"}
    assert witness["root"] in g["roots"] and witness["cycle"]
    v, _, _ = replay(g, witness["root"], witness["stem"], True)
    assert v == witness["entry"]
    v, arrows, states = replay(g, v, witness["cycle"] * 2, True)
    assert v == witness["entry"]
    v1, _, _ = replay(g, witness["entry"], witness["cycle"], True)
    assert v1 == witness["entry"]
    if non_c:
        flags = c_flags(g)
        assert all(not flags[s] for s in states)
    if conflicting_cycle:
        edges = [[0, 0, 0, *arrow] for arrow in arrows]
        assert injection(edges, g["N"])[0] is None


def graph_semantics(g):
    assert g["status"] in ("COMPLETE", "CAPPED")
    adj, n, a = rows(g), g["N"], g["A"]
    assert len({frozen(s) for s in g["states"]}) == len(adj)
    assert len(set((e[0], e[1]) for e in g["edges"])) == len(g["edges"])
    expanded = g["expanded"]
    assert 0 <= expanded <= len(adj)
    if g["status"] == "COMPLETE":
        assert expanded == len(adj) and g["stop"] is None
    else:
        assert expanded < len(adj) and g["stop"] is not None
    assert len(g["edges"]) == expanded * a
    for v, row in enumerate(adj):
        assert [e[1] for e in row] == (list(range(a)) if v < expanded else [])
        for e in row:
            assert 0 <= e[2] < len(adj) and 0 <= e[3] < n and 0 <= e[4] < n
    if g["kind"] == "literal":
        roots = roots_deck(n, a)
        assert len(roots) == a**4 == len(g["roots"])
        assert [frozen(g["states"][r]) for r in g["roots"]] == roots
        for pair in g["states"]:
            for deck, h, p in frozen(pair):
                assert sorted(deck) == list(range(n))
                assert 0 <= len(h) <= 3 and all(0 <= x < a for x in h)
                assert -1 <= p < n
        for e in g["edges"]:
            pair = frozen(g["states"][e[0]])
            nxt, output = [], []
            for arm in pair:
                after, x = deck_step(arm, e[1], n, a)
                assert x != arm[2]
                assert decode_loc((inv(arm[0]), arm[1], arm[2]), x, n, a) == e[1]
                nxt.append(after)
                output.append(x)
            assert tuple(nxt) == frozen(g["states"][e[2]]) and output == e[3:]
            assert sigma(pair) == sigma(tuple(nxt))
            if compatible(pair):
                assert compatible(tuple(nxt)) and e[4] == sigma(pair)[e[3]]
        # Acyclic construction parents and an independent root-reachability BFS.
        assert len(g["parents"]) == len(adj)
        for v, parent in enumerate(g["parents"]):
            if parent is None:
                assert v in g["roots"]
            else:
                p, letter = parent
                assert p < v and adj[p][letter][2] == v
    else:
        expected = next(f for f in fixtures() if f["name"] == g["name"])
        assert g == expected
        flags = c_flags(g)
        assert all(not flags[e[0]] or flags[e[2]] for e in g["edges"])
        bad, _ = viable_permutation_bad(adj, n)
        assert all(not flags[v] or not bad[v] for v in range(len(adj)))
    reached, todo = set(g["roots"]), deque(g["roots"])
    while todo:
        for e in adj[todo.popleft()]:
            if e[2] not in reached:
                reached.add(e[2])
                todo.append(e[2])
    assert reached == set(range(len(adj)))


def summary_from_certificate(g, cert):
    adj, flags = rows(g), c_flags(g)
    base = dict(status=g["status"], N=g["N"], A=g["A"], states=len(adj),
                edges=len(g["edges"]), roots=len(g["roots"]), expanded=g["expanded"],
                C_states=sum(flags), C_entrance=cert["C_entrance"],
                eventual=cert["eventual"], uniform=cert["uniform"])
    if g["status"] == "COMPLETE":
        comps = cert["components"]
        base.update(components=len(comps), cyclic_components=sum(cyclic(c, adj) for c in comps),
                    cyclic_non_C=sum(cyclic(c, adj) and not any(flags[v] for v in c) for c in comps),
                    conflicting_cyclic_components=sum(x["mapping"] is None for x in cert["cyclic_maps"]),
                    C_bound=cert.get("C_bound"), uniform_bound=cert.get("uniform_bound"),
                    product_expansions=cert["product_expansions"])
    return base


def prose(s):
    return (f"Status {s['status']}: N={s['N']}, A={s['A']}; {s['states']} literal states, "
            f"{s['edges']} labelled edges, {s['roots']} ordered roots, {s['C_states']} C states.\n"
            f"Universal C entrance: {s['C_entrance']}. Each infinite word has an eventual "
            f"realized output bijection: {s['eventual']}. A uniform realized-tail burn exists: "
            f"{s['uniform']}. These are distinct quantifiers.\n")


def validate_certificate(g, cert):
    assert cert["status"] == g["status"]
    if g["status"] == "CAPPED":
        assert cert == dict(status="CAPPED", C_entrance="UNKNOWN", eventual="UNKNOWN", uniform="UNKNOWN")
        return
    adj, flags = rows(g), c_flags(g)
    assert cert["components"] == tarjan(adj)
    cyclic_comps = [c for c in cert["components"] if cyclic(c, adj)]
    assert [x["component"] for x in cert["cyclic_maps"]] == cyclic_comps
    actual_eventual = True
    for item in cert["cyclic_maps"]:
        inside = set(item["component"])
        all_edges = [e for v in inside for e in adj[v] if e[2] in inside]
        # Independent equality-kernel pair test; certify declared partial injection too.
        arrows = sorted(set((e[3], e[4]) for e in all_edges))
        conflict = any((x == z) != (y == w) for x, y in arrows for z, w in arrows)
        actual_eventual &= not conflict
        if conflict:
            assert item["mapping"] is None
        else:
            expected = [-1] * g["N"]
            for x, y in arrows:
                expected[x] = y
            assert item["mapping"] == expected
    assert type(cert["eventual"]) is bool and cert["eventual"] == actual_eventual
    if not cert["eventual"]:
        validate_lasso(g, cert["eventual_lasso"], conflicting_cycle=True)
    assert type(cert["C_entrance"]) is bool
    if not cert["C_entrance"]:
        validate_lasso(g, cert["C_lasso"], non_c=True)
    else:
        rank = cert["C_ranks"]
        assert len(rank) == len(adj)
        for v in range(len(adj)):
            assert rank[v] == (0 if flags[v] else 1 + max(rank[e[2]] for e in adj[v]))
            assert rank[v] >= 0
        assert cert["C_bound"] == max(rank[r] for r in g["roots"])
    if cert["uniform"] is False:
        witness = cert["uniform_lasso"]
        validate_lasso(g, witness)
        for k in (0, 1, 2, 5):
            entry, _, _ = replay(g, witness["root"], witness["stem"] + witness["cycle"] * k, True)
            assert entry == witness["entry"]
            _, arrows, _ = replay(g, entry, cert["uniform_exit"], True)
            # Both conflicting arrows are in EXIT, after every complete loop.
            assert any((x == z) != (y == w) for x, y in arrows for z, w in arrows)
    elif cert["uniform"] is True:
        bad, _ = viable_permutation_bad(adj, g["N"])
        assert cert["bad"] == bad
        ranks = cert["uniform_ranks"]
        assert len(ranks) == len(adj)
        for v in range(len(adj)):
            assert ranks[v] >= 0
            assert ranks[v] == (1 + max(ranks[e[2]] for e in adj[v]) if bad[v] else 0)
        assert cert["uniform_bound"] == max(ranks[r] for r in g["roots"])
    else:
        assert cert["uniform"] == "UNKNOWN" and "uniform_stop" in cert


FILES = ("GRAPH.json", "CERTIFICATE.json", "SUMMARY.json", "REPORT.txt")


def seal_bundle(directory):
    write(directory / "SEAL.json", {name: dict(sha256=sha(directory/name), bytes=(directory/name).stat().st_size)
                                   for name in FILES})


def emit_bundle(directory, graph):
    directory.mkdir(parents=True, exist_ok=False)
    cert = certificates(graph)
    summary = summary_from_certificate(graph, cert)
    write(directory / "GRAPH.json", graph)
    write(directory / "CERTIFICATE.json", cert)
    write(directory / "SUMMARY.json", summary)
    (directory / "REPORT.txt").write_text(prose(summary))
    seal_bundle(directory)
    verify_bundle(directory)
    return summary


def verify_bundle(directory):
    seals = read(directory / "SEAL.json")
    assert set(seals) == set(FILES)
    for name in FILES:
        assert seals[name] == dict(sha256=sha(directory/name), bytes=(directory/name).stat().st_size)
    g, cert, s = (read(directory/name) for name in FILES[:3])
    graph_semantics(g)
    validate_certificate(g, cert)
    assert s == summary_from_certificate(g, cert)
    assert (directory / "REPORT.txt").read_text() == prose(s)
    return s


def fault_controls(source, target):
    """Rehash mutations, so rejection must go beyond matching byte digests."""
    faults = ["changed_edge", "changed_output", "changed_root", "changed_certificate",
              "changed_status", "missing_edge", "duplicate_edge", "missing_state",
              "duplicate_state", "missing_root", "duplicate_root", "changed_report"]
    receipts = []
    originals = {name: (source/name).read_bytes() for name in FILES}
    for fault in faults:
        directory = target/fault
        directory.mkdir(parents=True)
        for name, data in originals.items():
            (directory/name).write_bytes(data)
        g, cert, s = (read(directory/name) for name in FILES[:3])
        if fault == "changed_edge":
            g["edges"][0][2] = (g["edges"][0][2] + 1) % len(g["states"])
        elif fault == "changed_output":
            g["edges"][0][3] ^= 1
        elif fault == "changed_root":
            g["roots"][0] = 1
        elif fault == "changed_certificate":
            cert["eventual"] = not cert["eventual"]
        elif fault == "changed_status":
            s["status"] = "CAPPED"
        elif fault == "missing_edge":
            g["edges"].pop()
        elif fault == "duplicate_edge":
            g["edges"].append(g["edges"][0])
        elif fault == "missing_state":
            g["states"].pop()
        elif fault == "duplicate_state":
            g["states"].append(g["states"][0])
        elif fault == "missing_root":
            g["roots"].pop()
        elif fault == "duplicate_root":
            g["roots"].append(g["roots"][0])
        elif fault == "changed_report":
            (directory/"REPORT.txt").write_text("Status COMPLETE: all three conclusions are true.\n")
        write(directory/"GRAPH.json", g)
        write(directory/"CERTIFICATE.json", cert)
        write(directory/"SUMMARY.json", s)
        seal_bundle(directory)
        try:
            verify_bundle(directory)
        except (AssertionError, KeyError, IndexError, ValueError, TypeError):
            receipts.append(dict(fault=fault, rehashed=True, semantic_rejection=True))
        else:
            raise AssertionError("mutation accepted: " + fault)
    return receipts


def prepare(out):
    check_clock("physical_controls")
    physical = physical_controls()
    checkpoint("01_physical", physical)
    check_clock("artificial_serialized_routes")
    out.mkdir(parents=True, exist_ok=False)
    answers = []
    expected = [(True, True, True, 0), (False, True, True, 0),
                (False, False, False, None), (False, True, False, None),
                (True, True, True, 1)]
    for g, truth in zip(fixtures(), expected):
        first, second = out/"first"/g["name"], out/"empty_rebuild"/g["name"]
        s = emit_bundle(first, g)
        rebuilt = emit_bundle(second, copy.deepcopy(g))
        assert manifest(first) == manifest(second) and s == rebuilt
        assert (s["C_entrance"], s["eventual"], s["uniform"], s["uniform_bound"]) == truth
        adj = rows(g)
        independent_bad, full_product_count = viable_permutation_bad(adj, g["N"])
        partial_bad, budget = [], [0]
        for v in range(len(adj)):
            word, _ = map_product(adj, v, g["N"], budget)
            partial_bad.append(word is not None)
        assert independent_bad == partial_bad
        answers.append(dict(name=g["name"], summary=s, exact_bad=partial_bad,
                            viable_permutation_states=full_product_count,
                            exhaustive_partial_map_expansions=budget[0], identical_rebuild=True))
    faults = fault_controls(out/"first"/"finite_positive_bound", out/"mutations")
    receipt = dict(physical=physical, artificial=answers, semantic_faults=faults,
                   all_controls_pass=True, utc=utc(), elapsed_seconds=elapsed())
    write(BASE/"CONTROLS.json", receipt)
    checkpoint("02_artificial_routes", receipt)
    freeze = dict(utc=utc(), start_utc=START, code_sha256=sha(Path(__file__)), caps=CAPS,
                  cells=CELLS, controls_sha256=sha(BASE/"CONTROLS.json"),
                  protocol_sha256=sha(BASE/"PROTOCOL.md"),
                  root_rule="ALL ordered pairs of length-two words from identity reset",
                  producer_carriers="CLOSED until own scientific seal", worker_count=1,
                  uniform_method="forward full partial-injection BFS, no backward distances",
                  no_scientific_repairs=True)
    write(BASE/"FREEZE.json", freeze)
    print(json.dumps(dict(prepared=True, physical=physical, fixtures=len(answers), faults=len(faults))), flush=True)


def pilot(out):
    check_clock("256_expanded_N6_A3_pilot")
    assert read(BASE/"FREEZE.json")["code_sha256"] == sha(Path(__file__))
    out.mkdir(parents=True, exist_ok=False)
    began = time.monotonic()
    timings = {}
    t = time.monotonic()
    graph = build_literal(6, 3, 256)
    timings["construction"] = time.monotonic()-t
    t = time.monotonic()
    s = emit_bundle(out/"first", graph)
    timings["independent_transition_certificate_report_replay"] = time.monotonic()-t
    t = time.monotonic()
    rebuilt = build_literal(6, 3, 256, deck_engine=True)
    emit_bundle(out/"empty_rebuild", rebuilt)
    assert manifest(out/"first") == manifest(out/"empty_rebuild")
    timings["direct_deck_empty_rebuild_and_verification"] = time.monotonic()-t
    # Pilot does NOT claim settling from a partial graph; the two distinct
    # answers are demonstrated through the same machinery by delayed-exit fixture.
    fixture = verify_bundle(BASE/"generated"/"preflight"/"first"/"delayed_conflicting_exit")
    assert fixture["eventual"] is True and fixture["uniform"] is False
    # Justified deck/history bound, not the exposed observed graph sizes.
    bounds = {f"N{n}_A{a}": 16*(a**5+2*a**4+a**3)*n*n for n, a in CELLS}
    per_vertex = (time.monotonic()-began)/256
    measured_bytes = sum(x["bytes"] for x in manifest(out/"first").values())
    construction_forecast = sum(bounds.values()) * per_vertex * 20
    # Worst-case owned product allowance is separately time-capped for all three
    # cells on BOTH construction and rebuild. This dominates observed fixtures.
    product_forecast = 2 * len(CELLS) * CAPS["phase_seconds"]
    forecast = 2 * construction_forecast + product_forecast + CAPS["delivery_seconds"]
    remaining = CAPS["task_seconds"]-elapsed()
    # Explicit worst-case serialized size per vertex for OUR format: full pair
    # <=128 bytes, <=3 edge records at32 bytes, parent<=20, partition/map
    # certificate<=160, summary/seal/witness slack<=512. Total<1024. Product
    # exploration lives in RAM; only its finite witness/count is serialized.
    storage_forecast = 2*sum(bounds.values())*1024
    receipt = dict(utc=utc(), timings_seconds=timings, summary=s,
                   empty_rebuild_identical=True, upper_bound_vertices=bounds,
                   overhead_factor=20, measured_bytes_per_pilot_vertex=measured_bytes/len(graph["states"]),
                   twice_construction_verification_rebuild_seconds=2*construction_forecast,
                   twice_product_phase_allowance_seconds=product_forecast,
                   delivery_seconds=CAPS["delivery_seconds"], forecast_seconds=forecast,
                   remaining_seconds=remaining, storage_forecast_bytes=storage_forecast,
                   pilot_separates_eventual_and_uniform=True,
                   allowed=forecast < remaining and storage_forecast < CAPS["storage"])
    write(BASE/"PILOT.json", receipt)
    checkpoint("03_pilot", receipt)
    print(json.dumps(receipt), flush=True)
    if not receipt["allowed"]:
        raise RuntimeError("PILOT_STOP")


def lift_check(directory):
    six = read(directory/"N6_A2"/"GRAPH.json")
    seven = read(directory/"N7_A2"/"GRAPH.json")
    def drop(pair):
        result = []
        for d, h, p in frozen(pair):
            assert d[6] == 6 and p != 6
            assert all(d[j] == j for j in (4, 5, 6))
            result.append((d[:6], h, p))
        return tuple(result)
    index = {frozen(s): v for v, s in enumerate(six["states"])}
    embedding = {v: index[drop(s)] for v, s in enumerate(seven["states"])}
    assert len(embedding) == len(index) == len(seven["states"])
    assert len(set(embedding.values())) == len(index)
    assert [embedding[r] for r in seven["roots"]] == six["roots"]
    six_edges = set(tuple(e) for e in six["edges"])
    for v, a, u, x, y in seven["edges"]:
        assert (embedding[v], a, embedding[u], x, y) in six_edges
    return dict(states=len(index), edges=len(six_edges), root_pairs=len(six["roots"]),
                bijective=True, direct_seven_card_construction=True,
                fixed_sites=[4, 5, 6], deleted_extra_card=6)


def traces(directory):
    result = {}
    for n, a in CELLS:
        name = f"N{n}_A{a}"
        g, cert = read(directory/name/"GRAPH.json"), read(directory/name/"CERTIFICATE.json")
        item = {}
        if cert.get("C_lasso"):
            w = cert["C_lasso"]
            _, arrows, _ = replay(g, w["entry"], w["cycle"], True)
            item["C_lasso"] = dict(witness=w, entry_state=g["states"][w["entry"]], arrows=arrows)
        if cert.get("uniform_lasso"):
            w = cert["uniform_lasso"]
            examples = []
            for k in (0, 1, 2, 5):
                common = w["stem"] + w["cycle"]*k + cert["uniform_exit"]
                end, arrows, _ = replay(g, w["root"], common, True)
                offset = len(w["stem"]) + k*len(w["cycle"])
                exit_arrows = arrows[offset:]
                pair = next((i, j) for i, (x, y) in enumerate(exit_arrows)
                            for j, (z, z2) in enumerate(exit_arrows)
                            if i < j and ((x == z) != (y == z2)))
                examples.append(dict(k=k, input_word=common, arrows=arrows, exit_offset=offset,
                                     conflicting_exit_indices=pair, end_state=end))
            item["uniform"] = dict(witness=w, entry_state=g["states"][w["entry"]],
                                    exit=cert["uniform_exit"], replays=examples)
        result[name] = item
    return result


def run_science(out, deck_engine=False):
    assert read(BASE/"FREEZE.json")["code_sha256"] == sha(Path(__file__))
    assert read(BASE/"PILOT.json")["allowed"]
    out.mkdir(parents=True, exist_ok=False)
    summaries = {}
    timings = {}
    for n, a in CELLS:
        name = f"N{n}_A{a}"
        check_clock(("empty_rebuild_" if deck_engine else "construct_") + name)
        began = time.monotonic()
        graph = build_literal(n, a, deck_engine=deck_engine)
        construction = time.monotonic()-began
        prop_began = time.monotonic()
        summaries[name] = emit_bundle(out/name, graph)
        timings[name] = dict(construction_seconds=construction,
                             product_certificate_verification_seconds=time.monotonic()-prop_began,
                             total_seconds=time.monotonic()-began)
        checkpoint(("rebuild_" if deck_engine else "full_") + name, dict(summary=summaries[name], timings=timings[name]))
        print(json.dumps(dict(cell=name, summary=summaries[name], timings=timings[name])), flush=True)
    lift = lift_check(out)
    write(out/"LIFT.json", lift)
    write(out/"WITNESS_TRACES.json", traces(out))
    write(out/"ALL_SUMMARIES.json", summaries)
    (out/"NUMERICAL_PROSE.txt").write_text("".join(prose(s) for s in summaries.values()))
    write(out/"SCIENCE_SEAL.json", manifest(out))
    write(BASE/("REBUILD_TIMINGS.json" if deck_engine else "TIMINGS.json"), timings)
    return summaries


def rebuild(out, first):
    check_clock("empty_rebuild")
    run_science(out, deck_engine=True)
    a, b = manifest(first), manifest(out)
    assert a == b
    receipt = dict(utc=utc(), identical_files=len(a), bytes=sum(x["bytes"] for x in a.values()),
                   all_graphs_certificates_witnesses_prose_byte_identical=True,
                   constructor="locations first; direct decks in genuinely empty rebuild storage",
                   first_manifest_sha256=sha(first/"SCIENCE_SEAL.json"),
                   second_manifest_sha256=sha(out/"SCIENCE_SEAL.json"))
    write(BASE/"RECONSTRUCTION.json", receipt)
    checkpoint("05_empty_rebuild", receipt)
    print(json.dumps(receipt), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["prepare", "pilot", "science", "rebuild", "verify", "manifest"])
    parser.add_argument("--out", type=Path)
    parser.add_argument("--first", type=Path)
    args = parser.parse_args()
    try:
        os.nice(5)
        priority = "nice +5"
    except OSError as exc:
        priority = f"below-normal request unavailable: {exc}"
    print(json.dumps(dict(mode=args.mode, utc=utc(), priority=priority, worker_count=1)), flush=True)
    if args.mode == "prepare":
        prepare(args.out)
    elif args.mode == "pilot":
        pilot(args.out)
    elif args.mode == "science":
        run_science(args.out)
    elif args.mode == "rebuild":
        rebuild(args.out, args.first)
    elif args.mode == "verify":
        print(json.dumps(verify_bundle(args.out)), flush=True)
    elif args.mode == "manifest":
        write(BASE/"GENERATED_MANIFEST.json", manifest(BASE/"generated"))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        write(BASE/"generated"/"LAST_FAILURE.json", dict(utc=utc(), elapsed=elapsed(),
                                                       error=repr(error), code_sha256=sha(Path(__file__))))
        raise
