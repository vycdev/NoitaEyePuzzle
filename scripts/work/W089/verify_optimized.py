"""Recheck optimizer witnesses and bounds using independent min-cost transport."""

import math
import random
from collections import Counter, deque

from decoys import GENERATED, LENGTHS, RESULTS, write_json
from verify_main import PositionalModel, counts, digest, load, parse, replay_window


def minimum_transport(supply, demand, costs):
    """Successive shortest augmenting paths for an integral transport problem."""
    rows, cols = sorted(supply), sorted(demand)
    row_nodes = {label: i + 1 for i, label in enumerate(rows)}
    col_nodes = {label: i + len(rows) + 1 for i, label in enumerate(cols)}
    sink = len(rows) + len(cols) + 1
    outgoing = [[] for _ in range(sink + 1)]
    arcs = []

    def arc(left, right, cap, cost):
        i = len(arcs)
        outgoing[left].append(i)
        arcs.append([left, right, cap, cost])
        outgoing[right].append(i + 1)
        arcs.append([right, left, 0, -cost])
        return i

    for label, amount in supply.items():
        arc(0, row_nodes[label], amount, 0)
    for label, amount in demand.items():
        arc(col_nodes[label], sink, amount, 0)
    indices = {
        (left, right): arc(row_nodes[left], col_nodes[right], min(supply[left], demand[right]), cost)
        for (left, right), cost in costs.items()
        if supply[left] and demand[right]
    }

    remaining = sum(supply.values())
    assert remaining == sum(demand.values())
    while remaining:
        distance = [math.inf] * len(outgoing)
        prior = [None] * len(outgoing)
        distance[0] = 0
        queue = deque([0])
        queued = {0}
        while queue:
            left = queue.popleft()
            queued.remove(left)
            for idx in outgoing[left]:
                _, right, cap, cost = arcs[idx]
                candidate = distance[left] + cost
                if cap and candidate < distance[right]:
                    distance[right], prior[right] = candidate, idx
                    if right not in queued:
                        queue.append(right)
                        queued.add(right)
        if prior[sink] is None:
            return None
        reverse_path = []
        right = sink
        while right:
            edge = prior[right]
            reverse_path.append(edge)
            right = arcs[edge][0]
        amount = min(arcs[edge][2] for edge in reverse_path)
        for edge in reverse_path:
            arcs[edge][2] -= amount
            arcs[edge ^ 1][2] += amount
        remaining -= amount
    return Counter({pair: arcs[idx ^ 1][2] for pair, idx in indices.items() if arcs[idx ^ 1][2]})


class BoundReplay:
    def __init__(self, inventory, start, end, integer_weight):
        self.inventory = Counter(inventory)
        self.inventory[""] = 1
        self.groups = {}
        self.cache = {}
        for center in sorted({start, *(label[1:] for label in inventory)}):
            rows = {key: n for key, n in inventory.items() if key[1:] == center}
            cols = {key: n for key, n in inventory.items() if key[:-1] == center}
            if center == start:
                rows[""] = 1
            if center == end:
                cols[""] = 1
            allowed = {
                (left, right): -integer_weight(left + right[-1]) if left and right else 0
                for left in rows for right in cols if left or right
            }
            self.groups[center] = (rows, cols, allowed)
            self.cache[center] = {}
        self.arcs = {arc for _, _, costs in self.groups.values() for arc in costs}

    def relax(self, require, exclude):
        total, result = 0, Counter()
        for center, (rows, cols, costs) in self.groups.items():
            required = frozenset(require & costs.keys())
            prohibited = frozenset(exclude & costs.keys())
            cache = self.cache[center]
            key = (required, prohibited)
            if key not in cache:
                supply, demand = Counter(rows), Counter(cols)
                for left, right in required:
                    supply[left] -= 1
                    demand[right] -= 1
                if min(supply.values()) < 0 or min(demand.values()) < 0:
                    cache[key] = None
                else:
                    residual = minimum_transport(
                        supply, demand, {pair: value for pair, value in costs.items() if pair not in prohibited}
                    )
                    if residual is None:
                        cache[key] = None
                    else:
                        residual.update(required)
                        cache[key] = (-sum(costs[pair] * amount for pair, amount in residual.items()), residual)
            bound = cache[key]
            if bound is None:
                return None
            total += bound[0]
            result.update(bound[1])
        return total, result

    def disconnected(self, flow):
        neighbours = {node: set() for node in self.inventory}
        for left, right in flow:
            neighbours[left].add(right)
            neighbours[right].add(left)
        remaining = set(neighbours)
        while remaining:
            first = min(remaining)
            stack, component = [first], {first}
            while stack:
                for node in neighbours[stack.pop()] - component:
                    component.add(node)
                    stack.append(node)
            remaining.difference_update(component)
            if "" not in component:
                yield component

    def certify(self, claim, root, budget=10000):
        unchecked = [(frozenset(), frozenset(), root)]
        steps = 0
        while unchecked:
            if steps >= budget:
                return False, steps
            required, prohibited, bound = unchecked.pop()
            if bound is None and steps:
                bound = self.relax(required, prohibited)
            steps += 1
            if bound is None or bound[0] <= claim:
                continue
            cuts = [
                sorted(edge for edge in self.arcs - prohibited if edge[0] not in part and edge[1] in part)
                for part in self.disconnected(bound[1])
            ]
            assert cuts, "Independent transport found a better connected solution"
            for edge in min(cuts, key=lambda edges: (len(edges), edges)):
                unchecked.append((required | {edge}, prohibited, None))
                prohibited = prohibited | {edge}
        return True, steps


def main():
    primary = load(RESULTS / "paired.json")
    bank = load(RESULTS / "uniform_banks.json")
    receipt = load(RESULTS / "optimized.json")
    for name in ("input", "evaluator", "seal"):
        assert digest(GENERATED / f"maximize.{name}.json") == receipt["hashes"][name]
    inputs = load(GENERATED / "maximize.input.json")
    answers = load(GENERATED / "maximize.evaluator.json")
    solve = load(GENERATED / "maximize.seal.json")
    audits = {}
    scale = receipt["integer_scale"]
    for language, answer in answers.items():
        runes, _ = parse(language)
        assert runes[:25] == inputs["books"][language]["train"]
        model = PositionalModel(runes[:25], 3)

        def weight(gram):
            return round(scale * math.log((model.joint[gram] + 1) / (model.prefix[gram[:2]] + 30)))

        occupied = [set() for _ in runes[25:]]
        for row in primary["books"][language]["rows"] + bank["batches"][language]["packets"]:
            for rune, start, width in row["offsets"]:
                occupied[rune].update(range(start, start + width))
        rng = random.Random(answer["seed"])
        audit = Counter()
        max_score_error = 0.0
        rows = zip(answer["packets"], solve["books"][language]["packets"], receipt["books"][language]["packets"])
        for row, alternative, report in rows:
            original_score, alternative_score = [], []
            changed = 0
            for width, offset, src, witness in zip(LENGTHS, row["offsets"], row["original"], alternative):
                rune, start, size = replay_window(runes[25:], occupied, width, rng)
                assert [rune, start, size] == offset and src == runes[rune + 25][start : start + size]
                candidate = witness["text"]
                assert len(src) == len(candidate) == width
                assert src[0] == candidate[0] and src[-1] == candidate[-1]
                bigrams = counts(src, 2)
                assert bigrams == counts(candidate, 2) and counts(src, 1) == counts(candidate, 1)
                candidate_score = model.score(candidate)
                max_score_error = max(max_score_error, abs(candidate_score - witness["real_score"]))
                assert sum(weight(candidate[i : i + 3]) for i in range(width - 2)) == witness["lower"]
                replay = BoundReplay(bigrams, src[0], src[-1], weight)
                root = replay.relax(frozenset(), frozenset())
                assert root[0] == witness["root_bound"]
                passed, steps = replay.certify(witness["upper"], root)
                assert passed
                audit["upper_bounds_certified"] += 1
                audit["exact_integer_optima_certified"] += witness["lower"] == witness["upper"]
                audit["independent_transport_nodes"] += steps
                changed += sum(a != b for a, b in zip(src, candidate))
                original_score.append(model.score(src))
                alternative_score.append(candidate_score)
            advantage = math.fsum(alternative_score) - math.fsum(original_score)
            assert abs(advantage - report["optimized_margin"]) < 1e-10
            outcome = advantage > 1e-6 and 4 * changed >= sum(LENGTHS)
            assert outcome == report["material_strict_win"]
            audit["material_strict_wins"] += outcome
        assert max_score_error < 1e-10
        audits[language] = dict(audit, max_body_score_error_nats=max_score_error)
    write_json(RESULTS / "optimized_replay.json", audits)


if __name__ == "__main__":
    main()
