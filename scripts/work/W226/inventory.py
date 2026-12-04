"""Verify whether named insertion witnesses fit the tree and label inventories."""

from collections import Counter, defaultdict
import hashlib
from itertools import combinations, product
import json
import random
import time

from plants import relations, verify
from protocol import (
    CLASSES, COORDINATES, FLANK, GREETING, HELD, LENGTHS, LETTERS, NAMES, OUT, TERMS,
    depths, published_tree, utc,
)
from run import checked, disjoint, input_and_walk, menu, score


FORKS = COORDINATES["published"]
HEAD = max(FORKS) + max(map(len, TERMS)) + FLANK
HEAD_LENGTHS = (HEAD,) * len(NAMES)
GLYPHS = tuple(range(CLASSES))
PREFIX_ATTEMPTS = 100
SUFFIX_ATTEMPTS = 4096
LAYOUT_ATTEMPTS = 5


def plans(trials):
    return tuple((trial.long, trial.short, trial.fork, trial.term) for trial in trials)


def geometry(trials):
    model = relations(FORKS, plans(trials), "insertion", HEAD_LENGTHS)
    graph = model.inequalities()
    assert max(map(len, graph.values())) < CLASSES
    usage = defaultdict(Counter)
    for i, row in enumerate(model.cells):
        for cell in row:
            usage[model.find(cell)][i] += 1
    return model, graph, usage


def domains(model, graph, usage, inventory, prefix):
    fixed = {model.find(cell): glyph for cell, glyph in zip(model.cells[0], prefix)}
    left = tuple(counts.copy() for counts in inventory)
    for node, glyph in fixed.items():
        for row, n in usage[node].items():
            left[row][glyph] -= n
            assert left[row][glyph] >= 0
    result = {}
    for letter, cell in model.names.items():
        node = model.find(cell)
        assert node not in fixed
        excluded = {fixed[neighbor] for neighbor in graph[node] if neighbor in fixed}
        result[letter] = tuple(glyph for glyph in GLYPHS if glyph not in excluded
                               and all(left[row][glyph] >= n for row, n in usage[node].items()))
    return result, fixed


def independent_geometry(trials, inventory, prefix):
    # Collapse the prefix tree with an earliest representative, then build
    # connected components of an undirected equality graph by traversal.
    tree = published_tree(FORKS)
    position = {
        (i, p): (min([i] + [j for j in range(i) if tree[j, i] > p]), p)
        for i in range(len(NAMES)) for p in range(HEAD)
    }
    edges = {vertex: set() for vertex in (*sorted(set(position.values())), *LETTERS)}

    def equal(a, b):
        edges[a].add(b)
        edges[b].add(a)

    for trial in trials:
        long, short, d, term = trial.long, trial.short, trial.fork, trial.term
        for i, letter in enumerate(GREETING + term, d - FLANK):
            equal(position[long, i], letter)
        for q in range(FLANK):
            equal(position[long, d + len(term) + q], position[short, d + q])
    groups = {}
    for root in edges:
        if root in groups:
            continue
        todo = [root]
        while todo:
            vertex = todo.pop()
            if vertex not in groups:
                groups[vertex] = root
                todo.extend(edges[vertex])
    unequal = list(combinations(LETTERS, 2))
    unequal.extend((position[i, d], position[j, d]) for (i, j), d in tree.items())
    unequal.extend((position[i, p], position[i, p + 1])
                   for i in range(len(NAMES)) for p in range(HEAD - 1))
    if any(groups[a] == groups[b] for a, b in unequal):
        return None

    class_profiles = defaultdict(Counter)
    for (row, _), node in position.items():
        class_profiles[groups[node]][row] += 1
    fixed = {groups[position[0, p]]: glyph for p, glyph in enumerate(prefix)}
    forbidden = defaultdict(set)
    for a, b in unequal:
        x, y = groups[a], groups[b]
        if x in fixed:
            forbidden[y].add(fixed[x])
        if y in fixed:
            forbidden[x].add(fixed[y])
    used = Counter(prefix)
    result = {}
    for letter in LETTERS:
        vertex = groups[letter]
        minimum_counts = class_profiles[vertex]
        result[letter] = tuple(glyph for glyph in GLYPHS if glyph not in forbidden[vertex]
                               and all(inventory[row][glyph] >= n + used[glyph]
                                       for row, n in minimum_counts.items()))
    return result


def matching(choices, rng=None):
    owner = {}
    pools = {letter: list(labels) for letter, labels in choices.items()}
    if rng is not None:
        for labels in pools.values():
            rng.shuffle(labels)

    def augment(letter, visited):
        for glyph in pools[letter]:
            if glyph in visited:
                continue
            visited.add(glyph)
            if glyph not in owner or augment(owner[glyph], visited):
                owner[glyph] = letter
                return True
        return False

    for letter in sorted(pools, key=lambda x: (len(pools[x]), x)):
        if not augment(letter, set()):
            return None
    return {letter: glyph for glyph, letter in owner.items()}


def hall(choices):
    # Exact subset check, independent of the matching algorithm.
    letters = sorted(choices, key=lambda x: (len(choices[x]), x))
    masks = {letter: sum(1 << glyph for glyph in choices[letter]) for letter in letters}
    for number in range(1, len(letters) + 1):
        for subset in combinations(letters, number):
            union = 0
            for letter in subset:
                union |= masks[letter]
            count = bin(union).count("1")
            if count < number:
                return {"letters": "".join(subset), "available": count}
    return None


def qualify_matching():
    subsets = [labels for size in range(4) for labels in combinations(range(3), size)]
    checked_cases = 0
    for ranges in product(subsets, repeat=3):
        choices = dict(zip("ABC", ranges))
        brute = any(len(set(values)) == 3 for values in product(*ranges))
        assert brute == (matching(choices) is not None) == (hall(choices) is None)
        checked_cases += 1
    return checked_cases


def prefix_trial(model, graph, usage, chart, fixed, inventory, rng):
    used = {**fixed, **{model.find(model.names[letter]): glyph for letter, glyph in chart.items()}}
    capacities = tuple(counts.copy() for counts in inventory)

    def use(node, glyph):
        for body, n in usage[node].items():
            capacities[body][glyph] -= n
            assert capacities[body][glyph] >= 0

    for node, glyph in used.items():
        use(node, glyph)
    remaining = [node for node in graph if node not in used]
    rng.shuffle(remaining)
    remaining.sort(key=lambda root: (sum(usage[root].values()), len(graph[root])), reverse=True)
    for node in remaining:
        forbidden = {used[neighbor] for neighbor in graph[node] if neighbor in used}
        labels = [glyph for glyph in GLYPHS if glyph not in forbidden
                  and all(capacities[body][glyph] >= n for body, n in usage[node].items())]
        if not labels:
            return None
        used[node] = rng.choice(labels)
        use(node, used[node])
    return tuple(tuple(used[model.find(cell)] for cell in row) for row in model.cells), capacities


def fill_suffixes(prefix, capacities, rng):
    bodies = []
    counters = []
    for front, counts in zip(prefix, capacities):
        tail = [glyph for glyph in sorted(counts) for _ in range(counts[glyph])]
        for number in range(1, SUFFIX_ATTEMPTS + 1):
            rng.shuffle(tail)
            if front[-1] != tail[0] and all(x != y for x, y in zip(tail, tail[1:])):
                bodies.append(front + tuple(tail))
                counters.append(number)
                break
        else:
            return None
    return tuple(bodies), counters


def complete(index, model, graph, usage, choices, fixed, inventory, trials):
    rng = random.Random(f"W226|inventory|{index}")
    for attempt in range(1, PREFIX_ATTEMPTS + 1):
        chart = matching(choices, rng)
        assert chart is not None
        colored = prefix_trial(model, graph, usage, chart, fixed, inventory, rng)
        if colored is None:
            continue
        filled = fill_suffixes(*colored, rng)
        if filled is None:
            continue
        packet, draws = filled
        assert tuple(map(len, packet)) == LENGTHS
        assert tuple(map(Counter, packet)) == inventory
        verify(packet, chart, plans(trials), FORKS, "insertion")
        for cell, glyph in fixed.items():
            assert all(packet[i][p] == glyph for i, row in enumerate(model.cells)
                       for p, member in enumerate(row) if model.find(member) == cell)
        return packet, attempt, draws
    return None


def summarize(results):
    summary = defaultdict(Counter)
    for result in results:
        depths_key = result["forks"]
        terms_key = "+".join(result["terms"])
        for key in ("all", depths_key, terms_key):
            summary[key]["enumerated"] += 1
            summary[key][result["status"]] += 1
    return {key: dict(value) for key, value in summary.items()}


def main():
    started, elapsed, cpu = utc(), time.monotonic(), time.process_time()
    matching_checks = qualify_matching()
    eye, *_ = input_and_walk()
    inventory = tuple(map(Counter, eye))
    prefix = eye[0][:2]
    assert all(row[:2] == prefix for row in eye)
    trials = menu(eye, FORKS, depths(eye))
    joint = [pair for pair in combinations(trials, 2) if disjoint(*pair)
             and len(set(HELD[pair[0].term]).union(HELD[pair[1].term])) >= 2]
    all_layouts = [(trial,) for trial in trials] + joint
    feasibility = []
    examples = []
    completion_counts = Counter()
    found = set()
    for index, layout in enumerate(all_layouts):
        row = {
            "trials": [trial.row() for trial in layout],
            "forks": "+".join(map(str, sorted(trial.fork for trial in layout))),
            "terms": sorted(trial.term for trial in layout),
        }
        model, graph, usage = geometry(layout)
        reference = independent_geometry(layout, inventory, prefix)
        if any(node in neighbors for node, neighbors in graph.items()):
            assert reference is None
            row["status"] = "tree_conflict"
        else:
            choices, fixed = domains(model, graph, usage, inventory, prefix)
            assert choices == reference
            chart = matching(choices)
            obstruction = hall(choices)
            assert (chart is None) == (obstruction is not None)
            row["domain_sizes"] = {letter: len(labels) for letter, labels in choices.items()
                                   if usage[model.find(model.names[letter])]}
            if obstruction is not None:
                row["status"] = "inventory_conflict"
                row["hall"] = obstruction
            else:
                row["status"] = "chart_feasible"
                key = row["forks"]
                if len(layout) == 2 and key not in found and completion_counts[key] < LAYOUT_ATTEMPTS:
                    completion_counts[key] += 1
                    result = complete(index, model, graph, usage, choices, fixed, inventory, layout)
                    row["completion_attempted"] = True
                    if result is not None:
                        packet, attempts, suffix_draws = result
                        _, local, joint_hits = checked(packet, trials, FORKS)
                        assert set(layout).issubset(local) and score(joint_hits) >= 2
                        found.add(key)
                        examples.append({
                            "index": index, "trials": row["trials"], "forks": key,
                            "prefix_attempts": attempts, "suffix_draws": suffix_draws,
                            "score": score(joint_hits), "local": len(local),
                            "synthetic_packet_sha256": hashlib.sha256(json.dumps(packet).encode()).hexdigest(),
                        })
        feasibility.append(row)
    single_summary = summarize(feasibility[:len(trials)])
    joint_summary = summarize(feasibility[len(trials):])
    record = {
        "start": started, "end": utc(), "seconds": time.monotonic() - elapsed,
        "cpu_seconds": time.process_time() - cpu, "tiny_matching_checks": matching_checks,
        "single_summary": single_summary, "joint_summary": joint_summary,
        "completion_layout_attempts": completion_counts, "examples": examples, "feasibility": feasibility,
    }
    (OUT / "inventory.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps({k: record[k] for k in ("single_summary", "joint_summary",
                                           "completion_layout_attempts", "examples")}))


if __name__ == "__main__":
    main()
