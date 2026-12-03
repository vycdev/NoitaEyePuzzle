"""Check whether ten bipartite charts attain the lower bound for all 18 maps."""

from collections import Counter, deque
from itertools import combinations
import json
from pathlib import Path
import random

from run import (DOMAIN_SIZES, RESULTS, closure, complete_edges, invoke, load_maps, planted,
                 replay, save, utc)

W075 = Path("results/work/W075/construct_eye.json")


def two_color(count, edges):
    adjacency = [[] for _ in range(count)]
    for a, b in edges:
        adjacency[a].append(b)
        adjacency[b].append(a)
    shade = [-1] * count
    for start in range(count):
        if shade[start] >= 0:
            continue
        shade[start] = 0
        pending = deque([start])
        while pending:
            a = pending.popleft()
            for b in adjacency[a]:
                if shade[b] == shade[a]:
                    return None
                if shade[b] < 0:
                    shade[b] = 1 - shade[a]
                    pending.append(b)
    return shade


def across(edge, mask):
    a, b = edge
    return ((mask >> a) & 1) != ((mask >> b) & 1)


def best_cuts(count, edges):
    scores = {mask: sum(across(edge, mask) for edge in edges) for mask in range(0, 1 << count, 2)}
    best = max(scores.values())
    return best, [mask for mask, size in scores.items() if size == best]


def test_cuts():
    all_edges = tuple(combinations(range(5), 2))
    for mask in range(1 << len(all_edges)):
        edges = tuple(edge for i, edge in enumerate(all_edges) if mask & (1 << i))
        count, _ = best_cuts(5, edges)
        best = next(size for size in range(len(edges), -1, -1)
                    if any(two_color(5, keep) for keep in combinations(edges, size)))
        assert best == count
    return 1 << len(all_edges)


def verify(maps, witness, cut=None):
    pairs, charts = witness["pairs"], witness["charts"]
    assert len(pairs) == len(maps) and len({tuple(sorted(pair)) for pair in pairs}) == len(maps)
    arrows = replay(83, maps, witness)
    groups, issue = closure(83, len(charts), maps, pairs)
    assert not issue
    assert all(len({charts[a][x] for a, x in group}) == 1 for group in groups)
    if cut is not None:
        assert all(across(pair, cut) for pair in pairs)
    return {"arrows": arrows, "components": len(groups),
            "nonsingleton_components": sum(len(group) > 1 for group in groups)}


def native(maps, cut, starting, radius, cap, seed=None):
    packet = [f"83 10 {len(maps)} {cut} {radius} {cap}"]
    for arrows in maps:
        packet += [str(len(arrows))] + [f"{x} {y}" for x, y in arrows]
    packet += [f"{a} {b}" for a, b in starting]
    options = (str(seed),) if seed is not None else ()
    result, = invoke("free_pairs", "\n".join(packet) + "\n", cap + 60, options)
    if result["status"] == "SAT":
        result["replay"] = verify(maps, result["witness"], cut)
        result["changed_fixed"] = [i for i, pair in enumerate(starting)
                                   if pair[0] >= 0 and list(pair) != result["witness"]["pairs"][i]]
        assert len(result["changed_fixed"]) <= radius
    return result


def controls():
    tested = []
    checked = test_cuts()
    cut = sum(1 << i for i in range(5, 10))
    for i in range(3):
        seed = 106801 + i
        rng = random.Random(seed ^ 217)
        edges = sorted(rng.sample(complete_edges(5, 5), 18))
        maps, supplied = planted(83, 5, 5, edges, DOMAIN_SIZES, seed)
        starting = supplied["pairs"][:15] + [(-1, -1)] * 3
        for j in rng.sample(range(15), i):
            starting[j] = starting[j][::-1]
        result = native(maps, cut, starting, i, 10)
        assert result["status"] == "SAT", result
        tested.append({"seed": seed, "orientations_reversed": i, "result": result})
    save("ten_controls", {"small_graphs": checked, "plants": tested, "finished": utc()})


def existing_sources(hashes):
    capacity = json.loads((RESULTS / "lower15_wide_eye.json").read_text())
    proper = json.loads((RESULTS / "proper16_eye.json").read_text())
    assert capacity["inputs"] == proper["inputs"] == hashes
    public = next(row["witness"] for row in capacity["tested"] if row["status"] == "SAT")
    edge_drop = next(row["result"]["witness"] for row in proper["cases"] if row["result"]["status"] == "SAT")
    return ((public, 4), (edge_drop, 5))


def main():
    controls()
    maps, hashes = load_maps()
    report = json.loads(W075.read_text())
    assert report["input_sha256"] == hashes
    known = next(row["witness"] for row in report["rows"] if row["charts"] == 10 and row["status"] == "SAT")
    replayed = verify(maps, known)
    pairs = [tuple(pair) for pair in known["pairs"]]
    colors = two_color(10, pairs)
    output = {"existing_witness": {"replay": replayed, "bipartite": colors is not None},
              "inputs": hashes, "started": utc()}
    if colors is not None:
        output.update({"status": "SAT", "witness": known,
                       "cut": sum(1 << i for i, color in enumerate(colors) if color)})
        save("ten_eye", output)
        return
    maximal, cuts = best_cuts(10, pairs)
    output.update({"maximum_cut": maximal, "maximum_cut_count": len(cuts), "attempts": []})
    starts = [("W075", mask, [pair if across(pair, mask) else (-1, -1) for pair in pairs]) for mask in cuts]
    for i, (witness, left) in enumerate(existing_sources(hashes), 1):
        for append_to_second in (0, 1):
            cut = sum(1 << i for i in range(left, 9)) | (append_to_second << 9)
            starting = [tuple(pair) for pair in witness["pairs"]]
            assert all(pair == (-1, -1) or across(pair, cut) for pair in starting)
            starts.append((f"W106 witness {i}", cut, starting))
    output["planned"] = len(starts)
    remaining = 240.0
    for i, (source, cut, start) in enumerate(starts):
        cap = remaining / (len(starts) - i)
        result = native(maps, cut, start, 3, cap)
        remaining -= result["cpu_s"]
        output["attempts"].append({"source": source, "cut": cut, "cap_s": cap, "search": result})
        output["finished"] = utc()
        output["status"] = result["status"] if result["status"] == "SAT" else "UNKNOWN"
        save("ten_eye", output)
        if result["status"] == "SAT":
            return


if __name__ == "__main__":
    main()
