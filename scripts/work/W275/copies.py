"""Check literal equality and chart-independent contradictions at fixed passages."""

import random
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations

import orbit
import qualify
import torus
import trial

ATLAS = trial.ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
IDENTITY = tuple(range(83))


@dataclass(frozen=True)
class Pair:
    window: str
    left: tuple
    right: tuple


@dataclass(frozen=True)
class Edge:
    pair: Pair
    source: int
    target: int

    def reverse(self):
        return Edge(Pair(self.pair.window, self.pair.right, self.pair.left), self.target, self.source)


def windows():
    aliases = {name[0].upper() + name[-1]: name for name in trial.NAMES}
    lengths = dict(zip(trial.NAMES, qualify.LENGTHS))
    raw = ATLAS.read_text(encoding="utf-8")
    pattern = re.compile(r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)"
                         r" \| (-?\d+) \| (\d+) \|", re.M)
    output = {}
    for key, a, start_a, end_a, b, start_b, end_b, displacement, length in pattern.findall(raw):
        a, b = aliases[a], aliases[b]
        start_a, end_a, start_b, end_b, displacement, length = map(
            int, (start_a, end_a, start_b, end_b, displacement, length)
        )
        assert 0 <= start_a < end_a <= lengths[a] and 0 <= start_b < end_b <= lengths[b]
        assert start_b - start_a == displacement and end_a - start_a == end_b - start_b == length
        output[key] = [Pair(key, (a, start_a + i), (b, start_b + i)) for i in range(length)]
    assert list(output) == [f"P{i:02d}" for i in range(1, 19)]
    return output


def read_cell(sequences, coordinate):
    name, cell = coordinate
    return sequences[name][cell + 1]


def score(find_match, passages):
    global_pairs, per_window = {}, {}
    for key, pairs in passages.items():
        hits = 0
        for pair in pairs:
            match = find_match(pair.left, pair.right)
            coordinate_pair = tuple(sorted((pair.left, pair.right)))
            previous = global_pairs.setdefault(coordinate_pair, match)
            assert previous == match
            hits += match
        per_window[key] = hits
    return {"match": sum(global_pairs.values()), "eligible": len(global_pairs),
            "per_window": per_window,
            "exact_windows": [key for key, hits in per_window.items() if hits == len(passages[key])]}


def named_scores(texts, passages):
    def equal(a, b):
        return texts[a[0]][a[1]] == texts[b[0]][b[1]]
    return score(equal, passages)


def rank_maps(setting, coordinate):
    name, cell = coordinate
    swap = name.startswith("west") and setting.swap_west
    return orbit.clock_tables(setting.layout, swap, setting.sign, setting.axis)[cell % 20]


def inverse(mapping):
    return tuple(sorted(IDENTITY, key=mapping.__getitem__))


@lru_cache(maxsize=None)
def transport(setting, left, right):
    a, b = rank_maps(setting, left), rank_maps(setting, right)
    return tuple(b[x] for x in inverse(a))


def exact_scores(sequences, chart, setting, passages):
    rank = {label: i for i, label in enumerate(chart)}

    def equal(a, b):
        expected = transport(setting, a, b)[rank[read_cell(sequences, a)]]
        return chart[expected] == read_cell(sequences, b)

    return score(equal, passages)


def orbit_groups(sequences, setting, passages):
    groups = defaultdict(list)
    for pairs in passages.values():
        for pair in pairs:
            edge = Edge(pair, read_cell(sequences, pair.left), read_cell(sequences, pair.right))
            mapping = transport(setting, pair.left, pair.right)
            groups[mapping].append(edge)
            groups[inverse(mapping)].append(edge.reverse())
    return groups


@lru_cache(maxsize=None)
def direct_transport(setting, left, right):
    dr_a, dc_a = setting.translation(*left)
    dr_b, dc_b = setting.translation(*right)
    undo = torus.walk_table(setting.layout, -dr_a % 9, -dc_a % 10)
    forward = torus.walk_table(setting.layout, dr_b % 9, dc_b % 10)
    return tuple(forward[undo[rank][0]][0] for rank in IDENTITY)


def walked_groups(sequences, setting, passages):
    groups = defaultdict(list)
    for key, pairs in passages.items():
        left_name, left_start = pairs[0].left
        right_name, right_start = pairs[0].right
        values_a = sequences[left_name][1 + left_start:1 + left_start + len(pairs)]
        values_b = sequences[right_name][1 + right_start:1 + right_start + len(pairs)]
        for i, (left_glyph, right_glyph) in enumerate(zip(values_a, values_b)):
            left, right = (left_name, left_start + i), (right_name, right_start + i)
            groups[direct_transport(setting, left, right)].append(Edge(Pair(key, left, right), left_glyph, right_glyph))
            groups[direct_transport(setting, right, left)].append(Edge(Pair(key, right, left), right_glyph, left_glyph))
    return groups


@lru_cache(maxsize=None)
def cycle_lengths(mapping):
    unseen, lengths = set(IDENTITY), set()
    while unseen:
        start = min(unseen)
        cursor = start
        length = 0
        while cursor in unseen:
            unseen.remove(cursor)
            length += 1
            cursor = mapping[cursor]
        assert cursor == start
        lengths.add(length)
    return lengths


def find_witness(groups, included):
    for mapping, observations in groups.items():
        edges = {}
        for edge in observations:
            if edge.pair.window not in included:
                continue
            if mapping == IDENTITY and edge.source != edge.target:
                return "identity", (edge,)
            previous = edges.setdefault(edge.source, edge)
            if previous.target != edge.target:
                return "branch", (previous, edge)
        visited = set()
        for first in edges:
            path, cursor = {}, first
            while cursor in edges and cursor not in path and cursor not in visited:
                path[cursor] = edges[cursor]
                cursor = edges[cursor].target
            if cursor in path:
                cycle = list(path.values())[list(path).index(cursor):]
                if len(cycle) not in cycle_lengths(mapping):
                    return "cycle", tuple(cycle)
            visited.update(path)
    return None


@lru_cache(maxsize=None)
def return_periods(mapping):
    lengths = set()
    for rank in IDENTITY:
        cursor = mapping[rank]
        duration = 1
        while cursor != rank:
            cursor = mapping[cursor]
            duration += 1
        lengths.add(duration)
    return frozenset(lengths)


def independently_reject(groups, included):
    for mapping, observations in groups.items():
        relation = {(e.source, e.target) for e in observations if e.pair.window in included}
        sources = {a for a, _ in relation}
        if len(relation) != len(sources) or (mapping == IDENTITY and any(a != b for a, b in relation)):
            return True
        arrows = dict(relation)
        periods = return_periods(mapping)
        for start in sources:
            cursor = arrows[start]
            seen = {start}
            while cursor in sources and cursor not in seen:
                seen.add(cursor)
                cursor = arrows[cursor]
            if cursor == start and len(seen) not in periods:
                return True
    return False


def verify_witness(witness, sequences, setting, included):
    reason, edges = witness
    mapping = direct_transport(setting, edges[0].pair.left, edges[0].pair.right)
    for edge in edges:
        assert edge.pair.window in included
        assert direct_transport(setting, edge.pair.left, edge.pair.right) == mapping
        assert read_cell(sequences, edge.pair.left) == edge.source
        assert read_cell(sequences, edge.pair.right) == edge.target
    if reason == "identity":
        assert len(edges) == 1 and mapping == IDENTITY and edges[0].source != edges[0].target
    elif reason == "branch":
        a, b = edges
        assert a.source == b.source and a.target != b.target
    else:
        assert len({e.source for e in edges}) == len(edges)
        assert all(e.target == nxt.source for e, nxt in zip(edges, edges[1:] + edges[:1]))
        assert len(edges) not in return_periods(mapping)


def certify(sequences, physically_read, setting, passages):
    primary = orbit_groups(sequences, setting, passages)
    independent = walked_groups(physically_read, setting, passages)
    assert {key: Counter(edges) for key, edges in primary.items()} == {
        key: Counter(edges) for key, edges in independent.items()
    }
    all_keys = frozenset(passages)
    checks = [(f"only {key}", {key}) for key in passages]
    checks += [("drop " + " ".join(omit) if omit else "all", all_keys.difference(omit))
               for n in range(3) for omit in combinations(passages, n)]
    witnesses, verdicts = {}, {}
    for label, included in checks:
        witness = find_witness(primary, included)
        assert bool(witness) == independently_reject(independent, included)
        if witness is not None:
            verify_witness(witness, physically_read, setting, included)
            witnesses.setdefault(witness, len(witnesses) + 1)
        verdicts[label] = witnesses.get(witness)
    certificates = {
        identifier: {"reason": witness[0], "edges": [
            {"window": e.pair.window, "left": e.pair.left, "right": e.pair.right,
             "source": e.source, "target": e.target} for e in witness[1]
        ]} for witness, identifier in witnesses.items()
    }
    return {"group_count_including_inverses": len(primary),
            "first_witness_by_subset": verdicts, "certificates": certificates}


def connect_copies(source, passages):
    neighbors = defaultdict(set)
    for pairs in passages.values():
        for pair in pairs:
            neighbors[pair.left].add(pair.right)
            neighbors[pair.right].add(pair.left)
    output = {name: list(text) for name, text in source.items()}
    seen = set()
    for name in trial.NAMES:
        for cell, char in enumerate(source[name]):
            beginning = (name, cell)
            if beginning not in neighbors or beginning in seen:
                continue
            seen.add(beginning)
            stack = [beginning]
            while stack:
                current = stack.pop()
                output[current[0]][current[1]] = char
                discovered = neighbors[current] - seen
                stack.extend(discovered)
                seen.update(discovered)
    return {name: "".join(text) for name, text in output.items()}


def qualification(passages):
    sources, _ = qualify.source_texts()
    for index, setting in enumerate(torus.PRIMARY):
        original = {}
        for b, (name, length) in enumerate(zip(trial.NAMES, qualify.LENGTHS)):
            source = sources["FI" if (index + b) % 2 == 0 else "EN"]
            start = 211 * index + 137 * b
            original[name] = source[start:start + length]
        truth = connect_copies(original, passages)
        chart = list(IDENTITY)
        for shuffled in (False, True):
            if shuffled:
                random.Random(20261205275 + index).shuffle(chart)
            sequences = {
                name: [110] + orbit.encode(text, name.startswith("west"), setting.layout,
                                             setting.swap_west, setting.sign, setting.axis, chart)
                for name, text in truth.items()
            }
            geometry = {}
            for name, sequence in sequences.items():
                rows = trial.synthetic_rows(sequence)
                geometry[name] = rows, trial.triangles(rows), sequence
            summaries, outputs = trial.run_menu(sequences, chart, geometry, [setting])
            assert outputs[setting.label] == truth
            result = named_scores(outputs[setting.label], passages)
            assert result == exact_scores(sequences, chart, setting, passages)
            assert result["exact_windows"] == list(passages)
            assert summaries[setting.label]["palette"] == sum(qualify.LENGTHS)
            witness = find_witness(orbit_groups(sequences, setting, passages), passages)
            assert witness is None
            assert not independently_reject(walked_groups(sequences, setting, passages), passages)

    p = Pair("P00", ("east1", 0), ("west1", 1))
    rotate = tuple((i + 1) % 83 for i in range(83))
    faults = {"identity": {IDENTITY: [Edge(p, 0, 1)]},
              "branch": {rotate: [Edge(p, 0, 1), Edge(p, 0, 2)]},
              "cycle": {rotate: [Edge(p, 0, 1), Edge(p, 1, 0)]}}
    for kind, group in faults.items():
        assert find_witness(group, {"P00"})[0] == kind
        assert independently_reject(group, {"P00"})
    return {"exact_copy_packets": 8, "alternate_common_namings": 8, "faults_detected": list(faults)}
