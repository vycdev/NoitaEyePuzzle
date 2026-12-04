"""Chart-independent necessary checks on declared same-source passage pairs."""

from collections import Counter, defaultdict, deque
from hashlib import sha256
import itertools
import json
import random
import time

from model import LENGTHS, MENU, MODULUS, OUT, load_atlas
from run import EulerSampler, NULLS, NULL_SEED, canonical_eyes, exact_order, no_doubles
from palette_bound import PALETTES

CONTROL_SEED = 20261204024641
ORDERS = (41, 82)


def path_to_root(parents, glyph):
    steps = []
    while glyph in parents:
        parent, edge = parents[glyph]
        steps.append(edge)
        glyph = parent
    return steps


def graph_check(edges, order):
    """Propagate relative phases and extract a compact contradiction when present."""
    adjacency = defaultdict(list)
    for edge in edges:
        a, b, delta, _ = edge
        adjacency[a].append((b, delta, edge))
        adjacency[b].append((a, -delta, edge))
    seen = {}
    forced_zero = []
    for root in adjacency:
        if root in seen:
            continue
        seen[root] = 0
        queue = deque([root])
        parents = {}
        phases = {0: root}
        alias = None
        bad_edge = None
        while queue:
            a = queue.popleft()
            for b, step, edge in adjacency[a]:
                expected = (seen[a] + step) % order
                if b in seen:
                    if seen[b] != expected and bad_edge is None:
                        bad_edge = a, b, edge
                else:
                    parents[b] = a, edge
                    seen[b] = expected
                    if expected in phases and alias is None:
                        alias = phases[expected], b
                    phases[expected] = b
                    queue.append(b)
        if bad_edge is not None:
            a, b, edge = bad_edge
            if parents:
                other_edge = next(iter(parents.values()))[1]
                witness = [edge, other_edge, *path_to_root(parents, a), *path_to_root(parents, b)]
                return {"type": "multi_glyph_forced_zero", "edges": list(dict.fromkeys(witness))}
            forced_zero.append(edge)
            if len(forced_zero) > 1:
                return {"type": "two_forced_zero_glyphs", "edges": forced_zero}
        if alias is not None:
            a, b = alias
            witness = path_to_root(parents, a) + path_to_root(parents, b)
            return {"type": "shared_phase", "aliased_glyphs": [a, b], "edges": witness}
    return None


class PhaseForest:
    """Independent disjoint-set representation of phase differences."""

    def __init__(self, order):
        self.order = order
        self.parent = {}
        self.delta = {}

    def root(self, vertex):
        if vertex not in self.parent:
            self.parent[vertex] = vertex
            self.delta[vertex] = 0
        neighbor = self.parent[vertex]
        if neighbor != vertex:
            root, shift = self.root(neighbor)
            self.delta[vertex] = (self.delta[vertex] + shift) % self.order
            self.parent[vertex] = root
        return self.parent[vertex], self.delta[vertex]

    def add(self, a, b, step):
        root_a, phase_a = self.root(a)
        root_b, phase_b = self.root(b)
        difference = (phase_a + step - phase_b) % self.order
        if root_a == root_b:
            return difference == 0
        self.parent[root_b] = root_a
        self.delta[root_b] = difference
        return True


def union_check(edges, order):
    forest = PhaseForest(order)
    bad = [a for a, b, d, _ in edges if not forest.add(a, b, d)]
    zero_roots = {forest.root(vertex)[0] for vertex in bad}
    if len(zero_roots) > 1:
        return False
    occupied = defaultdict(set)
    for v in forest.parent:
        root, phase = forest.root(v)
        if phase in occupied[root] or (occupied[root] and root in zero_roots):
            return False
        occupied[root].add(phase)
    return True


def checked_obstruction(edges, order):
    witness = graph_check(edges, order)
    assert (witness is None) == union_check(edges, order)
    if witness is not None:
        assert graph_check(witness["edges"], order) is not None
        assert not union_check(witness["edges"], order)
    return witness


def registered_edges(packet, windows):
    return {
        label: [
            (packet[i][a + k], packet[j][b + k], b - a, (label, k))
            for k in range(length)
        ]
        for label, i, a, j, b, length in windows
    }


def subsets(rows, order):
    labels = tuple(rows)
    passing = [0] * (len(labels) + 1)
    largest = []
    checks = 0

    def visit(selected, edges, start):
        nonlocal largest, checks
        passing[len(selected)] += 1
        if not largest or len(selected) > len(largest[0]):
            largest = [selected]
        elif len(selected) == len(largest[0]):
            largest.append(selected)
        for i in range(start, len(labels)):
            label = labels[i]
            combined = edges + rows[label]
            checks += 1
            if checked_obstruction(combined, order) is None:
                visit(selected + (label,), combined, i + 1)

    visit((), [], 0)
    return passing, largest, checks


def connected_cells(windows):
    size = sum(LENGTHS)
    offsets = tuple(itertools.accumulate(LENGTHS, initial=0))
    forest = PhaseForest(1)
    for _, i, a, j, b, length in windows:
        for k in range(length):
            forest.add(offsets[i] + a + k, offsets[j] + b + k, 0)
    components = [forest.root(v)[0] for v in range(size)]
    return [components[a:b] for a, b in zip(offsets, offsets[1:])]


def copied_plant(rng, windows, clock, palette):
    copies = connected_cells(windows)
    priors = defaultdict(set)
    successors = defaultdict(set)
    for body in copies:
        for left, right in zip(body, body[1:]):
            priors[right].add(left)
            successors[left].add(right)
    factor = pow(clock.count, clock.sign, MODULUS)
    inverse = pow(factor, -1, MODULUS)
    ranks = {}
    for group in dict.fromkeys(group for row in copies for group in row):
        banned = {ranks[p] * inverse % MODULUS for p in priors[group] if p in ranks}
        banned.update(ranks[p] * factor % MODULUS for p in successors[group] if p in ranks)
        if group in priors[group]:
            banned.add(0)
        ranks[group] = rng.choice(sorted(palette - banned))
    chart = list(range(MODULUS))
    rng.shuffle(chart)
    ciphertext = [
        bytes(
            chart[clock.lookup[(power * ranks[group] + clock.count) % MODULUS]]
            for group, power in zip(row, clock.powers(len(row)))
        )
        for row in copies
    ]
    assert all(map(no_doubles, ciphertext))
    for _, i, a, j, b, length in windows:
        assert all(ranks[copies[i][a + k]] == ranks[copies[j][b + k]] for k in range(length))
    return ciphertext


def corrupt(packet, window):
    _, i, a, j, b, length = window
    left, right = packet[i], packet[j]
    for first, second in itertools.combinations(range(length), 2):
        if left[a + first] == left[a + second]:
            continue
        changed = bytearray(right)
        for position in (first, second):
            changed[b + position] = left[a + position]
        if no_doubles(changed):
            assert changed != right
            result = packet.copy()
            result[j] = bytes(changed)
            return result
    raise RuntimeError("Two distinct P01 self-loops unavailable without adjacent doubles")


def planted_controls(windows, rng):
    checks = []
    declared = [clock for clock, shift, *_ in MENU if shift == 0]
    for order in ORDERS:
        clocks = [clock for clock in declared if exact_order(clock.count) == order]
        for case in range(12):
            clock = clocks[case % len(clocks)]
            language = ("EN", "FI")[(case + case // len(clocks)) % 2]
            truth = copied_plant(rng, windows, clock, PALETTES[language])
            decoy = corrupt(truth, windows[0])
            assert checked_obstruction(sum(registered_edges(truth, windows).values(), []), order) is None
            negative = checked_obstruction(registered_edges(decoy, windows)["P01"], order)
            assert negative is not None
            checks.append({
                "order": order, "setting": clock.label, "palette": language,
                "planted_sha256": sha256(b"".join(truth)).hexdigest(),
                "corrupt_sha256": sha256(b"".join(decoy)).hexdigest(), "corrupt_witness": negative,
            })
    return checks


def tiny_graph_oracle(rng):
    cases = Counter()
    for mod, count in ((5, 2), (7, 2)):
        order = next(i for i in range(1, mod) if pow(count, i, mod) == 1)
        for case in range(60):
            fields = list(range(mod))
            rng.shuffle(fields)
            edges = []
            for n in range(rng.randrange(1, 10)):
                a, d = rng.randrange(mod), rng.randrange(-8, 9)
                factor = pow(count, d, mod)
                b = fields.index(factor * fields[a] % mod) if case % 2 else rng.randrange(mod)
                edges.append((a, b, d, ("tiny", n)))
            obstruction = checked_obstruction(edges, order)
            scaled = [(a, b, pow(count, d, mod)) for a, b, d, _ in edges]
            some_chart = any(
                all(trial[b] == factor * trial[a] % mod for a, b, factor in scaled)
                for trial in itertools.permutations(range(mod))
            )
            assert not (some_chart and obstruction)
            cases[f"chart_exists={some_chart}; obstruction={obstruction is not None}"] += 1
    return dict(cases)


def eye_results(target, windows, nulls, order):
    rows = registered_edges(target, windows)
    singles = {label: checked_obstruction(edges, order) for label, edges in rows.items()}
    paired = {
        a + "+" + b: checked_obstruction(rows[a] + rows[b], order)
        for a, b in itertools.combinations(rows, 2)
    }
    joint = checked_obstruction(sum(rows.values(), []), order)
    counts, largest, checks = subsets(rows, order)
    assert counts[1] == sum(witness is None for witness in singles.values())
    assert counts[2] == sum(witness is None for witness in paired.values())
    new_pair = next(
        ((a, b, paired[a + "+" + b]) for a, b in itertools.combinations(rows, 2)
         if singles[a] is None and singles[b] is None and paired[a + "+" + b] is not None),
        None,
    )
    null_stats = []
    for packet in nulls:
        decoy = registered_edges(packet, windows)
        null_stats.append({
            "rows_passing": sum(checked_obstruction(edges, order) is None for edges in decoy.values()),
            "joint_pass": checked_obstruction(sum(decoy.values(), []), order) is None,
        })
    return {
        "single_rows": singles, "first_new_pair_conflict": new_pair, "joint_witness": joint,
        "subset_checks_with_pruning": checks, "passing_by_size": counts,
        "all_maximal_size_survivors": largest, "nulls": null_stats,
    }


def main():
    start = time.perf_counter()
    rng = random.Random(CONTROL_SEED)
    windows = load_atlas()
    planted = planted_controls(windows, rng)
    tiny = tiny_graph_oracle(rng)
    eyes, chart, _ = canonical_eyes()
    assert chart == list(range(MODULUS))
    samplers = [EulerSampler(body) for body in eyes]
    null_rng = random.Random(NULL_SEED)
    nulls = [[bytes(sampler.draw(null_rng)) for sampler in samplers] for _ in range(NULLS)]
    main_receipt = json.loads((OUT / "main.json").read_bytes())
    assert [sha256(b"".join(packet)).hexdigest() for packet in nulls] == [
        item["sha256"] for item in main_receipt["eye_run"]["null_packets"]
    ]
    receipt = {
        "seed": CONTROL_SEED, "tiny": tiny, "planted_and_corrupted": planted,
        "order_cases": {order: eye_results(eyes, windows, nulls, order) for order in ORDERS},
        "runtime_seconds": time.perf_counter() - start,
    }
    destination = OUT / "copy_transport.json"
    destination.write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"{destination.name}  {receipt['runtime_seconds']:.3f}s")


if __name__ == "__main__":
    main()
