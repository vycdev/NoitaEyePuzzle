"""Certificate consumer. Physical checks use only the face->site engine.

No constructor flag, graph hash, or stored report is accepted as a proof.
"""
import collections
import hashlib
import json
from pathlib import Path
import physical_b as b


def require(test, message):
    if not test:
        raise ValueError(message)


def read(path):
    return json.loads(Path(path).read_text())


def canon_pair(pair):
    require(isinstance(pair, (list, tuple)) and len(pair) == 2, "missing arm")
    out = []
    for state in pair:
        require(len(state) == 3, "missing previous face/history")
        d, h, p = state
        out.append((tuple(d), tuple(h), p))
    return tuple(out)


def tarjan(g, allowed):
    """Independent iterative Tarjan, not the constructor's Kosaraju."""
    allowed = set(allowed)
    adj = {v: [e[1] for e in g["nodes"][v]["edges"] if e[1] in allowed] for v in allowed}
    index, low, on, stack, parts = {}, {}, set(), [], []
    for root in sorted(allowed):
        if root in index:
            continue
        index[root] = low[root] = len(index)
        stack.append(root)
        on.add(root)
        frames = [(root, 0)]
        while frames:
            v, i = frames[-1]
            if i < len(adj[v]):
                w = adj[v][i]
                frames[-1] = (v, i+1)
                if w not in index:
                    index[w] = low[w] = len(index)
                    stack.append(w)
                    on.add(w)
                    frames.append((w, 0))
                elif w in on:
                    low[v] = min(low[v], index[w])
            else:
                frames.pop()
                if low[v] == index[v]:
                    part = []
                    while True:
                        w = stack.pop()
                        on.remove(w)
                        part.append(w)
                        if w == v:
                            break
                    parts.append(sorted(part))
                if frames:
                    parent = frames[-1][0]
                    low[parent] = min(low[parent], low[v])
    return sorted(parts)


def is_cycle(g, part):
    return len(part) > 1 or any(e[1] == part[0] for e in g["nodes"][part[0]]["edges"])


def conflict(t, u):
    return (t[0] == u[0]) ^ (t[1] == u[1])


def validate_distance(g, distances, seeds):
    require(len(distances) == len(g["nodes"]), "distance length")
    seeds = set(seeds)
    for v, row in enumerate(g["nodes"]):
        require(type(distances[v]) is int and distances[v] >= -1, "invalid distance")
        ds = [distances[e[1]] for e in row["edges"] if distances[e[1]] >= 0]
        expected = 0 if v in seeds else 1+min(ds) if ds else -1
        require(distances[v] == expected, "false monitor reachability/rank")


def physical(g, k, root_rows=None):
    require(g["key"] == k, "key changed")
    n, alpha = k["N"], k["A"]
    for u in k["U"]:
        require(sorted(u) == list(range(n)), "nonpermutation action")
    states = [canon_pair(row["state"]) for row in g["nodes"]]
    require(len(set(states)) == len(states), "duplicate literal state")
    for pair in states:
        for d, h, p in pair:
            require(sorted(d) == list(range(n)), "nonpermutation deck")
            require(len(h) <= 3 and all(type(x) is int and 0 <= x < alpha for x in h), "invalid history")
            require(type(p) is int and -1 <= p < n, "missing/invalid previous face")
    expected_roots = root_rows if root_rows is not None else b.roots(k)
    require(len(g["roots"]) == len(expected_roots), "root omitted/duplicated")
    for stored, (u, v, pair) in zip(g["roots"], expected_roots):
        require(stored["left"] == list(u) and stored["right"] == list(v), "wrong ordered prefixes")
        require(states[stored["node"]] == canon_pair(pair), "false reset reachability")
    for i, row in enumerate(g["nodes"]):
        pair = states[i]
        require(row["C"] == b.compatible(pair), "false C")
        letters = [e[0] for e in row["edges"]]
        require(letters == (list(range(alpha)) if i < g["expanded"] else []), "omitted/duplicate edge")
        for letter, dest, x, y in row["edges"]:
            require(0 <= dest < len(states), "edge destination range")
            next_arms, outputs = [], []
            for s in pair:
                loc = b.from_deck(s)
                ns, out = b.tick(k, loc, letter)
                require(b.decode(k, loc, out) == letter, "inverse decoder")
                require(b.undo_locations(k, ns[0], letter) == loc[0], "inverse persistent action")
                if k["guard"]:
                    require(out != s[2], "adjacent double")
                next_arms.append(b.to_deck(ns))
                outputs.append(out)
            require(tuple(next_arms) == states[dest], "changed physical transition")
            require(outputs == [x, y], "changed physical output arrow")
            d, e = pair[0][0], pair[1][0]
            nd, ne = states[dest][0][0], states[dest][1][0]
            raw = tuple(e[d.index(face)] for face in range(n))
            newraw = tuple(ne[nd.index(face)] for face in range(n))
            require(raw == newraw, "persistent map covariance")
            if row["C"]:
                require(g["nodes"][dest]["C"] and raw[x] == y, "C not closed/covariant")
            guards = [s[2] == -1 or s[0].index(s[2]) >= alpha or not k["guard"] for s in pair]
            if pair[0][1] == pair[1][1] and all(guards):
                require(g["nodes"][dest]["C"], "inactive guard entry")
    return states


def structural(g):
    size = len(g["nodes"])
    require(0 <= g["expanded"] <= size, "bad expansion count")
    require(g["complete"] == (g["expanded"] == size), "false completeness")
    require((g["stop"] is None) == g["complete"], "contradictory stop reason")
    require(len(g["parents"]) == size, "parent certificate missing")
    roots = {r["node"] for r in g["roots"]}
    reached, todo = set(roots), collections.deque(sorted(roots))
    while todo:
        v = todo.popleft()
        for e in g["nodes"][v]["edges"]:
            require(0 <= e[1] < size, "edge out of range")
            if e[1] not in reached:
                reached.add(e[1])
                todo.append(e[1])
    require(len(reached) == size, "false reachability/unreachable component")
    for v, (parent, letter) in enumerate(g["parents"]):
        if v in roots:
            require([parent, letter] == [-1, -1], "root parent")
        else:
            require(0 <= parent < v, "false reachability parent")
            require(any(e[0] == letter and e[1] == v for e in g["nodes"][parent]["edges"]), "false parent edge")


def replay(g, v, word):
    trace = []
    for letter in word:
        matches = [e for e in g["nodes"][v]["edges"] if e[0] == letter]
        require(len(matches) == 1, "witness nonexistent edge")
        e = matches[0]
        trace.append(dict(node=v, state=g["nodes"][v]["state"], edge=e))
        v = e[1]
    return v, trace


def witness(g, w, allowed=None, require_conflict=False):
    require(0 <= w["root"] < len(g["roots"]), "false root witness")
    entry, trace = replay(g, g["roots"][w["root"]]["node"], w["stem"])
    require(entry == w["entry"] and trace == w["stem_trace"], "false stem")
    require(g["nodes"][entry]["state"] == w["entry_state"], "missing previous face in loop")
    require(len(w["cycle"]) > 0, "empty false loop")
    end, trace = replay(g, entry, w["cycle"]*2)
    middle, _ = replay(g, entry, w["cycle"])
    require(end == entry == middle, "false physical loop")
    require(trace == w["two_laps"], "changed full-state witness")
    if allowed is not None:
        require(all(t["node"] in allowed for t in trace), "lasso leaves prohibited set")
    half = len(w["cycle"])
    arrows = [t["edge"][2:] for t in trace[:half]]
    require(arrows == [t["edge"][2:] for t in trace[half:]], "two-lap output mismatch")
    if require_conflict:
        require(any(conflict(t, u) for t in arrows for u in arrows), "false recurrent conflict")


def rank_or_lasso(g, result, allowed, parts):
    allowed = set(allowed)
    cycles = [p for p in parts if is_cycle(g, p)]
    require(result["holds"] == (not cycles), "false property status")
    if cycles:
        require(result["rank"] is None and result["bound"] is None, "false rank on cycle")
        witness(g, result["witness"], allowed)
    else:
        ranks = result["rank"]
        require(result["witness"] is None and len(ranks) == len(g["nodes"]), "rank shape")
        for v, row in enumerate(g["nodes"]):
            expected = 1+max(ranks[e[1]] for e in row["edges"]) if v in allowed else 0
            require(type(ranks[v]) is int and ranks[v] == expected, "contradictory longest-path rank")
        require(result["bound"] == max(ranks[r["node"]] for r in g["roots"]), "false bound")


def proofs(g, c):
    if not g["complete"]:
        require(c == dict(status="CAPPED", C_entrance="UNKNOWN", eventual="UNKNOWN", uniform="UNKNOWN"), "prefix global claim")
        return
    require(c["status"] == "COMPLETE", "false report status")
    parts = tarjan(g, range(len(g["nodes"])))
    non_c = [v for v, r in enumerate(g["nodes"]) if not r["C"]]
    non_parts = tarjan(g, non_c)
    require(parts == c["components"] and non_parts == c["non_C_components"], "false SCC certificate")
    rank_or_lasso(g, c["C_entrance"], non_c, non_parts)
    cyclic_parts = [p for p in parts if is_cycle(g, p)]
    require([m["part"] for m in c["cyclic_maps"]] == cyclic_parts, "missing/false SCC map")
    conflicting = []
    n = g["key"]["N"]
    for part, m in zip(cyclic_parts, c["cyclic_maps"]):
        members = set(part)
        arrows = [e[2:] for v in part for e in g["nodes"][v]["edges"] if e[1] in members]
        f, reverse, consistent = {}, {}, True
        for x, y in arrows:
            if (x in f and f[x] != y) or (y in reverse and reverse[y] != x):
                consistent = False
            f[x], reverse[y] = y, x
        if consistent:
            require(m["map"] is not None and sorted(m["map"]) == list(range(n)), "false map permutation")
            require(all(m["map"][x] == y for x, y in arrows), "wrong arrow/map orientation")
        else:
            require(m["map"] is None, "false compatible SCC map")
            conflicting.append(part)
    require(c["eventual"]["holds"] == (not conflicting), "false eventual report")
    if conflicting:
        witness(g, c["eventual"]["witness"], require_conflict=True)
    else:
        require(c["eventual"]["witness"] is None, "spurious conflict witness")
    types = sorted({tuple(e[2:]) for row in g["nodes"] for e in row["edges"]})
    if c["uniform"]["holds"] == "UNKNOWN":
        require(c["uniform"]["status"] == "CAPPED" and c["uniform"]["reason"] in
                ("product_state_cap","product_seconds"), "unjustified UNKNOWN")
        require(c["bad_distance"] is None and c["monitors"] == [], "capped product promoted")
        require(c["monitor_state_count"] == len(g["nodes"])*(len(types)+1)+1, "capped monitor size")
        if c["uniform"]["reason"] == "product_state_cap":
            require(c["monitor_state_count"] > 16000000, "false product cap")
        return
    require([m["arrow"] for m in c["monitors"]] == [list(t) for t in types], "missing monitor type")
    for t, m in zip(types, c["monitors"]):
        seeds = [v for v, row in enumerate(g["nodes"])
                 if any(conflict(t, e[2:]) for e in row["edges"])]
        validate_distance(g, m["distance"], seeds)
    dist = {tuple(m["arrow"]): m["distance"] for m in c["monitors"]}
    seeds = [v for v, row in enumerate(g["nodes"])
             if any(dist[tuple(e[2:])][e[1]] >= 0 for e in row["edges"])]
    validate_distance(g, c["bad_distance"], seeds)
    bad = [v for v, d in enumerate(c["bad_distance"]) if d >= 0]
    bad_parts = tarjan(g, bad)
    rank_or_lasso(g, c["uniform"], bad, bad_parts)
    require(c["monitor_state_count"] == len(g["nodes"])*(len(types)+1)+1, "monitor size")
    if not c["uniform"]["holds"]:
        w = c["uniform"]["witness"]
        suffix = c["uniform"]["conflict_suffix"]
        _, trace = replay(g, w["entry"], suffix["word"])
        require(trace == suffix["trace"], "false conflict suffix trace")
        arrows = [t["edge"][2:] for t in trace]
        require(any(conflict(t, u) for t in arrows for u in arrows), "false delayed conflict")
        # Replay two physical laps followed by the certified finite exit conflict.
        _, delayed = replay(g, w["entry"], w["cycle"]*2+suffix["word"])
        require(delayed[-len(trace):] == trace, "delayed-conflict physical lift")


def independent_summary(g, c):
    s = dict(status="COMPLETE" if g["complete"] else "CAPPED", states=len(g["nodes"]),
             edges=sum(len(r["edges"]) for r in g["nodes"]), roots=len(g["roots"]),
             expanded=g["expanded"], C_states=sum(r["C"] for r in g["nodes"]), stop=g["stop"])
    if not g["complete"]:
        return s | {p: "UNKNOWN" for p in ("C_entrance", "eventual", "uniform")}
    for p in ("C_entrance", "eventual", "uniform"):
        s[p] = c[p]["holds"]
        w = c[p]["witness"]
        if w is not None:
            s[p+"_lasso"] = {key: w[key] for key in ("root", "stem", "cycle", "entry", "entry_state")}
    s.update(C_bound=c["C_entrance"]["bound"], uniform_bound=c["uniform"]["bound"],
             components=len(c["components"]), non_C_components=len(c["non_C_components"]),
             cyclic_non_C=sum(is_cycle(g, p) for p in c["non_C_components"]),
             conflicting_cyclic_components=sum(m["map"] is None for m in c["cyclic_maps"]),
             bad_states=sum(d >= 0 for d in c["bad_distance"]) if c["bad_distance"] is not None else "UNKNOWN",
             monitor_states=c["monitor_state_count"])
    if "conflict_suffix" in c["uniform"]:
        s["uniform_conflict_suffix"] = c["uniform"]["conflict_suffix"]["word"]
    return s


def bundle(dest, k=None, root_rows=None, instrument=False):
    dest = Path(dest)
    seal = read(dest/"SEAL.json")
    require(set(seal) == {"GRAPH.json", "CERTIFICATES.json", "SUMMARY.json", "TABLE.md"}, "bundle file set")
    for name, expected in seal.items():
        p = dest/name
        require(expected == dict(sha256=hashlib.sha256(p.read_bytes()).hexdigest(), bytes=p.stat().st_size), "bundle digest")
    g, c = read(dest/"GRAPH.json"), read(dest/"CERTIFICATES.json")
    structural(g)
    if not instrument:
        require(k is not None, "external expected key required")
        physical(g, k, root_rows)
    proofs(g, c)
    s = independent_summary(g, c)
    require(s == read(dest/"SUMMARY.json"), "false scientific report status/count")
    keys = ("status", "states", "edges", "roots", "C_states", "C_entrance", "eventual", "uniform",
            "C_bound", "uniform_bound", "cyclic_non_C", "conflicting_cyclic_components", "bad_states")
    text = "| Property | Result |\n|---|---|\n"+"\n".join(
        f"| {name} | {json.dumps(s.get(name, 'UNKNOWN'))} |" for name in keys)+"\n"
    require((dest/"TABLE.md").read_text() == text, "false table rendering")
    return s


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("destination")
    p.add_argument("--N", type=int, required=True)
    p.add_argument("--A", type=int, required=True)
    args = p.parse_args()
    k = b.key(args.N, args.A)
    k["S"] = [i+args.A if i < args.A else i-args.A if i < 2*args.A else i for i in range(args.N)]
    print(json.dumps(bundle(args.destination, k), sort_keys=True))
