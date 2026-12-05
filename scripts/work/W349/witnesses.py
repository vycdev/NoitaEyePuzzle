"""Match unique glyph pairs to unique late alignment components in W349."""

import argparse
import json
import random
import time
from collections import Counter, defaultdict, deque
from pathlib import Path

import capacity
import late
import replay
import screen
import sparse


OUT = screen.ROOT / "results/work/W349/witnesses.json"


def witnesses(bodies, edges, components, glyph_ids):
    pairs = [(glyph_ids[bodies[a[0]][a[1]]], glyph_ids[bodies[b[0]][b[1]]]) for a, b in edges]
    incidence = Counter(x for pair in pairs for x in pair)
    cells = []
    for component, (_, ids) in enumerate(components):
        occurrences = {tuple(sorted(pairs[i])) for i in ids if pairs[i][0] != pairs[i][1]}
        cells.extend((component, a, b) for a, b in sorted(occurrences))
    return cells, incidence


def renames(incidence, n, draws, stratified):
    groups = defaultdict(list)
    for v in range(n):
        degree = incidence[v] if stratified else 0
        groups[degree].append(v)
    rng = random.Random(34908002 if stratified else 34908001)
    for _ in range(draws):
        mapping = [None] * n
        for degree in sorted(groups):
            group = groups[degree]
            for i, j in zip(group, rng.sample(group, len(group))):
                mapping[i] = j
        yield mapping


def count_matching(chart):
    taken = {}

    def take(left, seen):
        for right in chart[left]:
            if right in seen:
                continue
            seen.add(right)
            if right not in taken or take(taken[right], seen):
                taken[right] = left
                return True
        return False

    return sum(take(left, set()) for left in chart)


def best_matching(cells, rename, collisions):
    assignments = [defaultdict(list) for _ in range(64)]
    for component, a, b in cells:
        for i in collisions[rename[a]][rename[b]]:
            assignments[i][component].append((a, b))
    scores = [count_matching(chart) for chart in assignments]
    best = max(scores)
    return [best, scores.index(best)]


def evaluate(cells, incidence, n, collisions, draws, detail=False):
    observed = best_matching(cells, range(n), collisions)
    nulls = {}
    tails = {}
    for title, strata in (("uniform", False), ("same_incidence", True)):
        values = [best_matching(cells, rename, collisions) for rename in renames(incidence, n, draws, strata)]
        if detail:
            nulls[title] = values
        tails[title] = 1 + sum(hit >= observed[0] for hit, _ in values)
    result = {"max_size": observed[0], "setting": observed[1], "tail_numerators": tails,
              "tail_denominator": draws + 1, "called": max(tails.values()) * 40 <= draws + 1}
    if detail:
        result["nulls"] = nulls
    return result


def augment_from_right(links):
    left_matched, right_matched = {}, {}
    for start in links:
        queue = deque([start])
        parents = {}
        seen_right = {start}
        while queue:
            v = queue.popleft()
            for u in links[v]:
                if u in parents:
                    continue
                parents[u] = v
                if u not in left_matched:
                    while u is not None:
                        v = parents[u]
                        previous_u = right_matched.get(v)
                        left_matched[u] = v
                        right_matched[v] = u
                        u = previous_u
                    queue.clear()
                    break
                old_v = left_matched[u]
                if old_v not in seen_right:
                    seen_right.add(old_v)
                    queue.append(old_v)
    return len(left_matched)


def audit(primary, result, palette, physical_components):
    physical_bodies, _ = replay.physical()
    _, late_cells = replay.coordinates()
    cohort = capacity.component_oracle([(a, b) for _, a, b in late_cells])
    assert physical_components == cohort
    positions = []
    total_incidence = Counter()
    for nodes, indices in cohort:
        name_pairs = set()
        for j in indices:
            _, (p, x), (q, y) = late_cells[j]
            a, b = physical_bodies[p][x], physical_bodies[q][y]
            total_incidence.update([a, b])
            if a != b:
                name_pairs.add(tuple(sorted((a, b))))
        positions.append(tuple(sorted(name_pairs)))
    raw_charts = replay.geometry(primary)
    for name, constrained in (("uniform", False), ("same_incidence", True)):
        sizes = sorted({total_incidence[v] if constrained else 0 for v in palette})
        strata = [[v for v in palette if (total_incidence[v] if constrained else 0) == size] for size in sizes]
        rng = random.Random(34908002 if constrained else 34908001)
        n_scores = len(result["nulls"][name])
        counts = []
        for i in range(-1, n_scores):
            rename = dict(zip(palette, palette)) if i == -1 else {
                v: q for group in strata for v, q in zip(group, rng.sample(group, len(group)))
            }
            warped = [[(pair, rename[pair[0]], rename[pair[1]]) for pair in row] for row in positions]
            scores = []
            for chart in raw_charts:
                links = defaultdict(set)
                for comp, row in enumerate(warped):
                    for pair, a, b in row:
                        if chart[a] == chart[b]:
                            links[pair].add(comp)
                scores.append(augment_from_right(links))
            top = max(scores)
            found = [top, scores.index(top)]
            if i == -1:
                assert found == [result["max_size"], result["setting"]]
            else:
                assert found == result["nulls"][name][i]
            counts.append(top)
        assert sum(size >= counts[0] for size in counts) == result["tail_numerators"][name]
    return 2 * n_scores


def run(utc):
    start = time.perf_counter()
    primary = json.loads(screen.OUTPUT.read_text(encoding="utf-8"))
    later = json.loads(late.OUT.read_text(encoding="utf-8"))
    sparse_results = json.loads(sparse.OUT.read_text(encoding="utf-8"))
    assert screen.sha(sparse.PACKETS) == sparse_results["regenerable_sparse_packet_sha256"]
    bodies = screen.read_bodies()
    (_, holdout), _ = screen.get_cells(screen.read_windows(), bodies)
    edges = [(a, b) for _, a, b in holdout]
    components = list(capacity.components(edges))
    palette = primary["palette"]
    glyph_ids = {v: i for i, v in enumerate(palette)}
    cells, incidence = witnesses(bodies, edges, components, glyph_ids)
    classes = [tuple(row[v] for v in palette) for row in screen.project_table()]
    collisions = screen.collision_index(classes)
    eye = evaluate(cells, incidence, len(palette), collisions, 1999, True)
    checked = audit(primary, eye, palette, components)
    total_setting = later["eye"]["nomination"][1]
    chart = classes[total_setting]
    selected = []
    for group, (_, covered) in enumerate(components):
        for i in covered:
            a, b = edges[i]
            x, y = sorted((bodies[a[0]][a[1]], bodies[b[0]][b[1]]))
            if x != y and chart[glyph_ids[x]] == chart[glyph_ids[y]]:
                selected.append([group, i, [x, y], chart[glyph_ids[x]]])
    assert len(selected) == later["eye"]["nomination"][0]
    packets = json.loads(sparse.PACKETS.read_text(encoding="utf-8"))
    scores = []
    for case in packets:
        if case["dose"] != [16, 24]:
            continue
        row = {"index": case["index"]}
        for arm, wire in case["packets"].items():
            candidates, histogram = witnesses(wire, edges, components, glyph_ids)
            row[arm] = evaluate(candidates, histogram, len(palette), collisions, 399)
        scores.append(row)
    true_calls = sum(item["positive"]["called"] for item in scores)
    false_calls = sum(item["wrong"]["called"] for item in scores)
    result = {
        "utc_before_run": utc,
        "physical_components": len(components),
        "incidence_strata": dict(sorted(Counter(incidence[i] for i in range(len(palette))).items())),
        "independent_eye_null_maxima_checked": checked,
        "total_count_winner_witnesses": selected,
        "total_count_winner_components": len({line[0] for line in selected}),
        "total_count_winner_glyph_pairs": len({tuple(line[2]) for line in selected}),
        "total_count_winner_dot_sets": len({line[3] for line in selected}),
        "eye": eye,
        "control_count": len(scores), "positive_calls": true_calls, "false_calls": false_calls,
        "control_qualified": len(scores) == 32 and true_calls >= 26 and false_calls <= 4,
        "control_scores": scores,
        "source_hashes": {str(file.relative_to(screen.ROOT)): screen.sha(file)
                          for file in (Path(__file__), screen.OUTPUT, late.OUT, sparse.OUT,
                                       screen.ATLAS_NOTE, screen.TRIGRAMS, screen.MESSAGES)},
        "elapsed_seconds": time.perf_counter() - start,
    }
    OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    print({k: v for k, v in eye.items() if k != "nulls"})
    print({k: v for k, v in result.items() if k not in (
        "eye", "control_scores", "total_count_winner_witnesses", "source_hashes",
    )})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="UTC timestamp from date -u")
    run(parser.parse_args().utc)
