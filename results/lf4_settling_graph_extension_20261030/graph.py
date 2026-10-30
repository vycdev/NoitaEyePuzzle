"""Literal BFS, canonical serialization, Kosaraju certificates, finite monitors."""
import collections
import hashlib
import json
import time
from pathlib import Path
import engines as a
import physical_b as b


def dump(path, obj):
    Path(path).write_text(json.dumps(obj, sort_keys=True, separators=(",", ":"))+"\n")


def load(path):
    return json.loads(Path(path).read_text())


def digest(path):
    p = Path(path)
    return dict(sha256=hashlib.sha256(p.read_bytes()).hexdigest(), bytes=p.stat().st_size)


def build(k, engine="A", limit=None, max_states=1000000,
          max_seconds=5400, max_bytes=1073741824, root_rows=None):
    start = time.monotonic()
    root_rows = root_rows if root_rows is not None else (a.roots(k) if engine == "A" else b.roots(k))
    nodes, parents, index, roots = [], [], {}, []

    def intern(pair, parent):
        pair = a.freeze_pair(pair)
        if pair not in index:
            index[pair] = len(nodes)
            nodes.append(dict(state=pair, C=a.compatible(pair) if engine == "A" else b.compatible(pair), edges=[]))
            parents.append(parent)
        return index[pair]

    for u, v, pair in root_rows:
        roots.append(dict(left=list(u), right=list(v), node=intern(pair, [-1, -1])))
    pos, stop = 0, None
    cache = {}

    def step(s, letter):
        ck = (s, letter)
        if ck not in cache:
            if engine == "A":
                cache[ck] = a.tick(k, s, letter)
            else:
                ns, y = b.tick(k, b.from_deck(s), letter)
                cache[ck] = b.to_deck(ns), y
        return cache[ck]

    while pos < len(nodes):
        if limit is not None and pos >= limit:
            stop = "pilot_expansion_limit"
            break
        if time.monotonic()-start >= max_seconds:
            stop = "construction_seconds"
            break
        pair = a.freeze_pair(nodes[pos]["state"])
        pending = []
        for letter in range(k["A"]):
            l, x = step(pair[0], letter)
            r, y = step(pair[1], letter)
            pending.append((letter, (l, r), x, y))
        added = len({p for _, p, _, _ in pending if p not in index})
        if len(nodes)+added > max_states:
            stop = "state_cap"
            break
        # Conservative allocation gate, checked also against exact serialized bytes.
        if (len(nodes)+added)*2048 > max_bytes:
            stop = "storage_cap"
            break
        for letter, dest, x, y in pending:
            nodes[pos]["edges"].append([letter, intern(dest, [pos, letter]), x, y])
        pos += 1
    result = dict(format="step415.literal.v1", key=k, roots=roots, nodes=nodes,
                  parents=parents, expanded=pos, complete=(pos == len(nodes)),
                  stop=stop if pos < len(nodes) else None)
    if len(json.dumps(result).encode()) > max_bytes:
        raise RuntimeError("FAILED_CONTROL: conservative storage estimator failed")
    return result


def sccs(g, allowed=None):
    """Iterative Kosaraju, returning canonical sorted components."""
    n = len(g["nodes"])
    allowed = set(range(n)) if allowed is None else set(allowed)
    adj = [[e[1] for e in row["edges"] if e[1] in allowed] for row in g["nodes"]]
    rev = [[] for _ in range(n)]
    for v in allowed:
        for w in adj[v]:
            rev[w].append(v)
    seen, order = set(), []
    for root in sorted(allowed):
        if root in seen:
            continue
        seen.add(root)
        stack = [(root, 0)]
        while stack:
            v, i = stack[-1]
            if i == len(adj[v]):
                stack.pop()
                order.append(v)
            else:
                w = adj[v][i]
                stack[-1] = v, i+1
                if w not in seen:
                    seen.add(w)
                    stack.append((w, 0))
    seen, parts = set(), []
    for root in reversed(order):
        if root in seen:
            continue
        seen.add(root)
        todo, part = [root], []
        while todo:
            v = todo.pop()
            part.append(v)
            for w in rev[v]:
                if w not in seen:
                    seen.add(w)
                    todo.append(w)
        parts.append(sorted(part))
    return sorted(parts)


def cyclic(g, part):
    return len(part) > 1 or any(e[1] == part[0] for e in g["nodes"][part[0]]["edges"])


def reach_distance(g, seeds):
    """Distance to a seed in the forward graph, via reverse multi-source BFS."""
    rev = [[] for _ in g["nodes"]]
    for v, row in enumerate(g["nodes"]):
        for e in row["edges"]:
            rev[e[1]].append(v)
    d = [-1]*len(rev)
    todo = collections.deque(sorted(set(seeds)))
    for v in todo:
        d[v] = 0
    while todo:
        w = todo.popleft()
        for v in rev[w]:
            if d[v] == -1:
                d[v] = d[w]+1
                todo.append(v)
    return d


def incompatible(t, u):
    return (t[0] == u[0]) != (t[1] == u[1])


def shortest(g, source, target, allowed=None):
    if source == target:
        return []
    allowed = set(range(len(g["nodes"]))) if allowed is None else set(allowed)
    parents, todo = {source: None}, collections.deque([source])
    while todo:
        v = todo.popleft()
        for e in g["nodes"][v]["edges"]:
            w = e[1]
            if w in allowed and w not in parents:
                parents[w] = (v, e[0])
                if w == target:
                    path = []
                    while parents[w] is not None:
                        v, letter = parents[w]
                        path.append(letter)
                        w = v
                    return path[::-1]
                todo.append(w)
    raise ValueError("unreachable path target")


def root_stem(g, node):
    path = []
    while g["parents"][node][0] >= 0:
        parent, letter = g["parents"][node]
        path.append(letter)
        node = parent
    root = next(i for i, r in enumerate(g["roots"]) if r["node"] == node)
    return root, path[::-1]


def follow(g, v, word):
    trace = []
    for letter in word:
        edge = next(e for e in g["nodes"][v]["edges"] if e[0] == letter)
        trace.append(dict(node=v, state=g["nodes"][v]["state"], edge=edge))
        v = edge[1]
    return v, trace


def lasso(g, part, special_edges=None):
    part = set(part)
    entry = min(part)
    root, stem = root_stem(g, entry)
    if special_edges is None:
        edge = next(e for e in g["nodes"][entry]["edges"] if e[1] in part)
        cycle = [edge[0]]+shortest(g, edge[1], entry, part)
    else:
        cycle, v = [], entry
        for src, e in special_edges:
            cycle += shortest(g, v, src, part)+[e[0]]
            v = e[1]
        cycle += shortest(g, v, entry, part)
    end, trace = follow(g, entry, cycle*2)
    assert end == entry and cycle
    _, stem_trace = follow(g, g["roots"][root]["node"], stem)
    return dict(root=root, stem=stem, cycle=cycle, entry=entry,
                entry_state=g["nodes"][entry]["state"],
                stem_trace=stem_trace, two_laps=trace)


def entrance(g, allowed):
    parts = sccs(g, allowed)
    cycles = [p for p in parts if cyclic(g, p)]
    if cycles:
        return dict(holds=False, rank=None, bound=None, witness=lasso(g, cycles[0]))
    allowed = set(allowed)
    ranks = [0]*len(g["nodes"])
    # Acyclic allowed subgraph: reverse sink elimination gives max entrance time.
    remaining = set(allowed)
    while remaining:
        ready = [v for v in sorted(remaining)
                 if all(e[1] not in remaining for e in g["nodes"][v]["edges"])]
        if not ready:
            raise ValueError("contradictory acyclic rank")
        for v in ready:
            ranks[v] = 1+max((ranks[e[1]] for e in g["nodes"][v]["edges"]), default=0)
        remaining.difference_update(ready)
    return dict(holds=True, rank=ranks,
                bound=max(ranks[r["node"]] for r in g["roots"]), witness=None)


def certify(g, product_cap=16000000, product_seconds=5400):
    if not g["complete"]:
        return dict(status="CAPPED", C_entrance="UNKNOWN", eventual="UNKNOWN", uniform="UNKNOWN")
    n = g["key"]["N"]
    parts = sccs(g)
    non_c = [v for v, row in enumerate(g["nodes"]) if not row["C"]]
    non_c_parts = sccs(g, non_c)
    maps, conflicts = [], []
    for part in parts:
        if not cyclic(g, part):
            continue
        members = set(part)
        edges = [(v, e) for v in part for e in g["nodes"][v]["edges"] if e[1] in members]
        f = a.partial_map([e[2:] for _, e in edges], n)
        maps.append(dict(part=part, map=f))
        if f is None:
            pair = next(((v, e), (w, f)) for i, (v, e) in enumerate(edges)
                        for w, f in edges[i+1:] if incompatible(e[2:], f[2:]))
            conflicts.append(lasso(g, part, pair))
    types = sorted({tuple(e[2:]) for row in g["nodes"] for e in row["edges"]})
    monitor_size = len(g["nodes"])*(len(types)+1)+1
    monitors = []
    product_start = time.monotonic()
    def capped(reason):
        return dict(status="COMPLETE", components=parts, non_C_components=non_c_parts,
                    C_entrance=entrance(g, non_c), cyclic_maps=maps,
                    eventual=dict(holds=not conflicts,witness=conflicts[0] if conflicts else None),
                    uniform=dict(holds="UNKNOWN",status="CAPPED",reason=reason,rank=None,bound=None,witness=None),
                    monitors=[],bad_distance=None,monitor_state_count=monitor_size)
    if monitor_size > product_cap:
        return capped("product_state_cap")
    for t in types:
        if time.monotonic()-product_start > product_seconds:
            return capped("product_seconds")
        seeds = [v for v, row in enumerate(g["nodes"])
                 if any(incompatible(t, e[2:]) for e in row["edges"])]
        monitors.append(dict(arrow=list(t), distance=reach_distance(g, seeds)))
    distances = {tuple(m["arrow"]): m["distance"] for m in monitors}
    pair_seeds = [v for v, row in enumerate(g["nodes"])
                  if any(distances[tuple(e[2:])][e[1]] >= 0 for e in row["edges"])]
    bad_d = reach_distance(g, pair_seeds)
    bad = [v for v, d in enumerate(bad_d) if d >= 0]
    uniform = entrance(g, bad)
    if not uniform["holds"]:
        entry = uniform["witness"]["entry"]
        v, word = entry, []
        while bad_d[v] > 0:
            e = next(e for e in g["nodes"][v]["edges"] if bad_d[e[1]] == bad_d[v]-1)
            word.append(e[0])
            v = e[1]
        e = next(e for e in g["nodes"][v]["edges"] if distances[tuple(e[2:])][e[1]] >= 0)
        t, v = tuple(e[2:]), e[1]
        word.append(e[0])
        d = distances[t]
        while d[v] > 0:
            e = next(e for e in g["nodes"][v]["edges"] if d[e[1]] == d[v]-1)
            word.append(e[0])
            v = e[1]
        e = next(e for e in g["nodes"][v]["edges"] if incompatible(t, e[2:]))
        word.append(e[0])
        _, trace = follow(g, entry, word)
        uniform["conflict_suffix"] = dict(word=word, trace=trace)
    return dict(status="COMPLETE", components=parts, non_C_components=non_c_parts,
                C_entrance=entrance(g, non_c), cyclic_maps=maps,
                eventual=dict(holds=not conflicts, witness=conflicts[0] if conflicts else None),
                uniform=uniform, monitors=monitors, bad_distance=bad_d,
                monitor_state_count=monitor_size)


def summary(g, c):
    out = dict(status=c["status"], states=len(g["nodes"]),
               edges=sum(len(row["edges"]) for row in g["nodes"]), roots=len(g["roots"]),
               expanded=g["expanded"], C_states=sum(row["C"] for row in g["nodes"]), stop=g["stop"])
    if not g["complete"]:
        return out | {p: "UNKNOWN" for p in ("C_entrance", "eventual", "uniform")}
    out.update({p: c[p]["holds"] for p in ("C_entrance", "eventual", "uniform")})
    out.update(C_bound=c["C_entrance"]["bound"], uniform_bound=c["uniform"]["bound"],
               components=len(c["components"]), non_C_components=len(c["non_C_components"]),
               cyclic_non_C=sum(cyclic(g, p) for p in c["non_C_components"]),
               conflicting_cyclic_components=sum(m["map"] is None for m in c["cyclic_maps"]),
               bad_states=sum(d >= 0 for d in c["bad_distance"]) if c["bad_distance"] is not None else "UNKNOWN",
               monitor_states=c["monitor_state_count"])
    for p in ("C_entrance", "eventual", "uniform"):
        w = c[p]["witness"]
        if w is not None:
            out[p+"_lasso"] = {key: w[key] for key in ("root", "stem", "cycle", "entry", "entry_state")}
    if "conflict_suffix" in c["uniform"]:
        out["uniform_conflict_suffix"] = c["uniform"]["conflict_suffix"]["word"]
    return out


def table_text(s):
    keys = ("status", "states", "edges", "roots", "C_states", "C_entrance", "eventual", "uniform",
            "C_bound", "uniform_bound", "cyclic_non_C", "conflicting_cyclic_components", "bad_states")
    return "\n".join(f"| {k} | {json.dumps(s.get(k, 'UNKNOWN'))} |" for k in keys)+"\n"


def write_bundle(dest, g, **proof_caps):
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=False)
    c = certify(g, **proof_caps)
    s = summary(g, c)
    dump(dest/"GRAPH.json", g)
    dump(dest/"CERTIFICATES.json", c)
    dump(dest/"SUMMARY.json", s)
    (dest/"TABLE.md").write_text("| Property | Result |\n|---|---|\n"+table_text(s))
    dump(dest/"SEAL.json", {p.name: digest(p) for p in sorted(dest.iterdir()) if p.is_file()})
    return s
