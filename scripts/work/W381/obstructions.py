"""Localize strict-order obstructions and certify comparison-omission bounds."""

import argparse
import hashlib
import json
import random
import resource
from collections import defaultdict, deque
from itertools import combinations
from time import process_time

from zigzag import OUT, compile_edges, frame, load_rows, save


def shortest_windows(word):
    best = len(word) + 1
    found = []
    for start in range(len(word) - 1):
        reach = {}
        adjacency = defaultdict(dict)
        for i in range(start, min(len(word) - 1, start + best - 1)):
            a, b = word[i:i + 2]
            source, dest = (a, b) if i % 2 == 0 else (b, a)
            descendants = reach.get(dest, 0) | (1 << dest)
            if descendants & (1 << source):
                path = edge_path(adjacency, dest, source)
                cycle = path + [i]
                length = i - start + 2
                if length < best:
                    best = length
                    found = []
                found.append({"start": start, "cycle": cycle})
                break
            predecessors = [glyph for glyph, targets in reach.items() if targets & (1 << source)]
            for glyph in predecessors + [source]:
                reach[glyph] = reach.get(glyph, 0) | descendants
            adjacency[source].setdefault(dest, i)
    return {"length": best if found else None, "windows": found}


def edge_path(adjacency, start, end):
    pending = deque([start])
    parents = {start: None}
    while end not in parents:
        source = pending.popleft()
        for dest, edge_id in adjacency[source].items():
            if dest not in parents:
                parents[dest] = (source, edge_id)
                pending.append(dest)
    path = []
    while end != start:
        end, edge_id = parents[end]
        path.append(edge_id)
    return path[::-1]


def min_length(windows):
    return min((row["length"] for row in windows if row["length"] is not None), default=None)


def walk(panels, seed):
    rng = random.Random(seed)
    output = []
    moves = 0
    for panel in panels:
        rows = []
        for word in panel:
            proposed = list(word)
            for _ in range(256):
                if len(proposed) < 2:
                    break
                i, j = sorted(rng.sample(range(len(proposed)), 2))
                if proposed[i] == proposed[j]:
                    reversed_part = proposed[i:j + 1][::-1]
                    moves += proposed[i:j + 1] != reversed_part
                    proposed[i:j + 1] = reversed_part
            rows.append(tuple(proposed))
        output.append(tuple(rows))
    return tuple(output), moves


def fingerprint(panels):
    return hashlib.sha256(json.dumps(panels, separators=(",", ":")).encode()).hexdigest()


def matched_branches(panels):
    anchor, anchor_moves = walk(panels, "W381|pair-anchor")
    reference = frame(panels, True)
    draws = []
    for number in range(199):
        proposed, moves = walk(anchor, f"W381|pair-null|{number}")
        native = frame(proposed, True)
        body = frame(proposed, False)
        draws.append({
            "number": number, "distance": sum(a != b for row, other in zip(reference, native)
                                               for a, b in zip(row, other)),
            "changed_rows": sum(row != other for row, other in zip(reference, native)),
            "nontrivial_moves": moves, "sha256": fingerprint(proposed),
            "body_min": min_length(map(shortest_windows, body)),
            "row_min": min_length(map(shortest_windows, native)),
        })
    return {"anchor_moves": anchor_moves, "anchor_sha256": fingerprint(anchor), "draws": draws}


def pair_groups(edges):
    groups = defaultdict(list)
    for index, edge in enumerate(edges):
        assert edge.left != edge.right
        pair = tuple(sorted((edge.left, edge.right)))
        parity = edge.parity ^ (edge.left > edge.right)
        groups[pair].append((index, edge.segment, parity))
    return groups


def minimum_chain(groups, removed, segment_panels=None):
    graph = defaultdict(list)
    for occurrences in groups.values():
        retained = [record for record in occurrences if record[0] not in removed]
        for (i, start, a), (j, end, b) in combinations(retained, 2):
            if segment_panels is not None and segment_panels[start] == segment_panels[end]:
                continue
            flip = a ^ b
            if start == end:
                if flip:
                    return [[i, j]]
                continue
            graph[start].append((end, flip, (i, j)))
            graph[end].append((start, flip, (i, j)))

    best = None
    for root in graph:
        target = (root, 1)
        queue = deque([(root, 0)])
        parent = {(root, 0): None}
        while queue and target not in parent:
            node, phase = queue.popleft()
            for dest, flip, pair in graph[node]:
                state = (dest, phase ^ flip)
                if state not in parent:
                    parent[state] = (node, phase), pair
                    queue.append(state)
        if target in parent:
            chain = []
            while parent[target] is not None:
                target, pair = parent[target]
                chain.append(list(pair))
            if best is None or len(chain) < len(best):
                best = chain[::-1]
    return best


def pack(groups):
    chains = []
    removed = set()
    while True:
        chain = minimum_chain(groups, removed)
        if chain is None:
            return chains
        chains.append(chain)
        removed.update(edge for pair in chain for edge in pair)


def mismatch_scores(groups, phases):
    scores = []
    for mask in range(1 << phases):
        score = 0
        for occurrences in groups.values():
            ascending = sum(((mask >> segment) & 1) ^ parity for _, segment, parity in occurrences)
            score += min(ascending, len(occurrences) - ascending)
        scores.append(score)
    return scores


def run(panels):
    output = {}
    for name in ("body", "row"):
        segments = frame(panels, name == "row")
        windows = [shortest_windows(word) for word in segments]
        groups = pair_groups(compile_edges(segments))
        output[name] = {"windows": windows, "packed_chains": pack(groups)}
        if name == "body":
            output[name]["minority_scores"] = mismatch_scores(groups, len(segments))
    odd_word = (0, 1, 3, 4, 1, 2, 3, 4, 2, 0)
    forced = ((0, 1, 6, 2, 3), (0, 1, 7, 4, 5), (2, 3, 8, 4, 5))
    planted = forced[:2] + ((2, 3, 8, 5, 4),)
    output["controls"] = {
        "odd_windows": shortest_windows(odd_word),
        "xor_triangle": pack(pair_groups(compile_edges(forced))),
        "xor_consistent": pack(pair_groups(compile_edges(planted))),
    }
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu-cap", type=int, required=True)
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (args.cpu_cap, args.cpu_cap))
    started = process_time()
    panels = load_rows()
    output = run(panels)
    output["matched_null"] = matched_branches(panels)
    output["cpu_seconds"] = process_time() - started
    save("obstructions.json", output)
    for name in ("body", "row"):
        windows = output[name]["windows"]
        chains = output[name]["packed_chains"]
        print({"scope": name, "local_min": min_length(windows),
               "segments_with_local_obstruction": sum(item["length"] is not None for item in windows),
               "packed_chains": len(chains), "shortest_chain": len(chains[0]) if chains else None})
    print({"body_minority_bound": min(output["body"]["minority_scores"]),
           "cpu_seconds": output["cpu_seconds"], "output": str(OUT / "obstructions.json")})


if __name__ == "__main__":
    main()
