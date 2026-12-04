"""Use uniform edge-pairing trails after forgetting transition orientation."""

import argparse
import itertools
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

from work.W056 import screen as w056
from work.W250.conditional_power import AUXILIARY, walk
from work.W250.exact import choose_flags
from work.W250.oracle import FIXTURES
from work.W250.replay import physical_starts
from work.W250.screen import (
    assess, disjoint_pairs, dump, grouped_and_replayed, maximal_runs, plant,
    relabel, relabel_controls, rng, run_starts, timestamp, verify_control,
)


DRAW_CAP = 10_000


def unordered_edges(sequence):
    return Counter(tuple(sorted((a, b))) for a, b in zip(sequence, sequence[1:]))


class Exhausted(RuntimeError):
    pass


class PairingSampler:
    def __init__(self, source):
        half_edges = (*itertools.chain.from_iterable(zip(source, source[1:])),
                      source[-1], source[0])
        incident = defaultdict(list)
        for half_edge, vertex in enumerate(half_edges):
            incident[vertex].append(half_edge)
        assert all(len(halves) % 2 == 0 for halves in incident.values())
        self.source = tuple(source)
        self.half_edges = half_edges
        self.incident = tuple(tuple(halves) for _, halves in sorted(incident.items()))
        self.closing = len(half_edges) - 2
        self.table = unordered_edges(source)

    def follow(self, partner):
        arrival = self.closing + 1
        result = [self.half_edges[arrival]]
        for _ in range(len(self.source)):
            departure = partner[arrival]
            if departure >= self.closing:
                if departure == self.closing and len(result) == len(self.source):
                    return tuple(result)
                return None
            arrival = departure ^ 1
            result.append(self.half_edges[arrival])
        raise AssertionError("A local pairing did not close its own circuit")

    def draw(self, stream):
        partner = [-1] * len(self.half_edges)
        for proposal in range(1, DRAW_CAP + 1):
            for pool in self.incident:
                ordered = list(pool)
                stream.shuffle(ordered)
                for a, b in zip(ordered[::2], ordered[1::2]):
                    partner[a], partner[b] = b, a
            visited = self.follow(partner)
            if visited is not None:
                assert visited[0] == self.source[0] and visited[-1] == self.source[-1]
                assert unordered_edges(visited) == self.table
                return visited, proposal
        raise Exhausted(f"unordered trail proposal cap for a run of {len(self.source)}")


def exhaustive_pairings(halves):
    if not halves:
        yield ()
        return
    for i in range(1, len(halves)):
        for rest in exhaustive_pairings(halves[1:i] + halves[i + 1:]):
            yield ((halves[0], halves[i]), *rest)


def brute_undirected(body):
    remaining = unordered_edges(body)
    outgoing = defaultdict(set)
    for a, b in remaining:
        outgoing[a].add(b)
        outgoing[b].add(a)
    states = []

    def descend(path):
        if len(path) == len(body):
            if path[-1] == body[-1]:
                states.append(tuple(path))
            return
        a = path[-1]
        for b in sorted(outgoing[a]):
            edge = tuple(sorted((a, b)))
            if remaining[edge]:
                remaining[edge] -= 1
                descend(path + (b,))
                remaining[edge] += 1

    descend(body[:1])
    return states


def neighbor_orders(edges):
    neighbors = defaultdict(set)
    for a, b in edges:
        neighbors[a].add(b)
        neighbors[b].add(a)
    return sorted((a, b, c) for b, adjacent in neighbors.items()
                  for a, c in itertools.permutations(sorted(adjacent), 2) if len({a, b, c}) == 3)


def orient_mixed(edges, order, start, end):
    """Orient the residual undirected edges while requiring the nominated path."""
    a, b, c = order
    residual = edges.copy()
    residual[tuple(sorted((a, b)))] -= 1
    residual[tuple(sorted((b, c)))] -= 1
    if min(residual.values()) < 0:
        return None
    residual = +residual
    neighbors = defaultdict(set)
    degrees = Counter()
    instances = []
    for (u, v), count in residual.items():
        neighbors[u].add(v)
        neighbors[v].add(u)
        degrees[u] += count
        degrees[v] += count
        instances.extend([(u, v)] * count)
    neighbors[a].add(c)
    neighbors[c].add(a)
    vertices = set(neighbors) | {start, end}
    reached = {start}
    agenda = [start]
    while agenda:
        adjacent = neighbors[agenda.pop()] - reached
        reached.update(adjacent)
        agenda.extend(adjacent)
    if reached != vertices:
        return None
    demands = {}
    for v in sorted(vertices):
        balance = int(v == start) - int(v == end) - int(v == a) + int(v == c)
        out, remainder = divmod(degrees[v] + balance, 2)
        if remainder or out < 0 or out > degrees[v]:
            return None
        demands[v] = out
    assert sum(demands.values()) == len(instances)
    slots, owned = {}, []
    for v, capacity in demands.items():
        slots[v] = tuple(range(len(owned), len(owned) + capacity))
        owned.extend([None] * capacity)
    adjacency = [slots[u] + slots[v] for u, v in instances]

    def assign(edge_id, visited):
        for slot in adjacency[edge_id]:
            if slot in visited:
                continue
            visited.add(slot)
            occupant = owned[slot]
            if occupant is None or assign(occupant, visited):
                owned[slot] = edge_id
                return True
        return False

    if not all(assign(index, set()) for index in range(len(instances))):
        return None
    oriented = Counter({(a, AUXILIARY): 1, (AUXILIARY, c): 1})
    for tail, possible in slots.items():
        for slot in possible:
            u, v = instances[owned[slot]]
            oriented[tail, v if tail == u else u] += 1
    augmented = walk(oriented, start, end)
    trail = tuple(b if v == AUXILIARY else v for v in augmented)
    assert unordered_edges(trail) == edges
    assert order in set(zip(trail, trail[1:], trail[2:]))
    return trail


def audit():
    cases = []
    for index, fixture in enumerate(FIXTURES):
        labels = sorted(set(fixture))
        relabel = dict(zip(labels, rng("unordered-tiny", index).sample(range(83), len(labels))))
        for original in (fixture, tuple(relabel[v] for v in fixture)):
            sampler = PairingSampler(original)
            exact = brute_undirected(original)
            labelled = Counter()
            rejected = 0
            groups = tuple(tuple(exhaustive_pairings(group)) for group in sampler.incident)
            for choice in itertools.product(*groups):
                partner = [-1] * len(sampler.half_edges)
                for a, b in itertools.chain.from_iterable(choice):
                    partner[a], partner[b] = b, a
                trail = sampler.follow(partner)
                if trail is None:
                    rejected += 1
                else:
                    labelled[trail] += 1
            assert len(exact) == len(labelled) and set(exact) == set(labelled)
            lift = math.prod(math.factorial(m) for m in sampler.table.values())
            assert set(labelled.values()) == {lift}
            actual = Counter()
            stream = rng("unordered-tiny-draw", len(cases))
            for _ in range(2048):
                draw, _ = sampler.draw(stream)
                actual[draw] += 1
            assert actual.keys() == labelled.keys()
            probability = 1 / len(exact)
            sd = math.sqrt(2048 * probability * (1 - probability))
            z = max(abs(n - 2048 * probability) / sd for n in actual.values()) if sd else 0
            assert z <= 6, (original, z)
            orders = {order for trail in exact for order in zip(trail, trail[1:], trail[2:])
                      if len(set(order)) == 3}
            feasible = {order for order in neighbor_orders(sampler.table)
                        if orient_mixed(sampler.table, order, original[0], original[-1]) is not None}
            assert orders == feasible
            cases.append({"sequence": original, "type_size": len(exact), "lift": lift,
                          "rejected_pairings": rejected, "max_z": z, "supported_orders": len(feasible)})
    return {"tiny": cases}


class Reference:
    def __init__(self, bodies, masks, runs):
        self.bodies, self.masks, self.runs = bodies, masks, runs
        self.models = tuple(tuple(PairingSampler(body[low:high]) for low, high in spans)
                            for body, spans in zip(bodies, runs))
        self.tables = tuple(map(unordered_edges, bodies))
        self.histograms = tuple(map(Counter, bodies))

    def draw(self, stream):
        packet = []
        attempts = []
        for body, spans, samplers in zip(self.bodies, self.runs, self.models):
            row = list(body)
            for (low, high), model in zip(spans, samplers):
                sample, count = model.draw(stream)
                row[low:high] = sample
                attempts.append(count)
            packet.append(tuple(row))
        return tuple(packet), attempts

    def verify(self, packet):
        for panel, body in enumerate(packet):
            assert all(body[pos] == self.bodies[panel][pos] for pos in self.masks[panel])
            assert Counter(body) == self.histograms[panel]
            assert unordered_edges(body) == self.tables[panel] and w056.no_doubles(body)
            for (low, high), model in zip(self.runs[panel], self.models[panel]):
                assert (body[low], body[high - 1]) == (model.source[0], model.source[-1])
                assert unordered_edges(body[low:high]) == model.table


def support(bodies, runs, starts, direct_starts, reference):
    possible = tuple(tuple(neighbor_orders(model.table) for model in panel)
                     for panel in reference.models)
    flags, witness_rules = choose_flags(possible)
    realized = {}
    for panel, order in flags:
        for index, candidates in enumerate(possible[panel]):
            if order in candidates:
                model = reference.models[panel][index]
                trail = orient_mixed(model.table, order, model.source[0], model.source[-1])
                if trail is not None:
                    realized[panel, order] = (index, trail)
                    break
    available = {}
    for key, comparisons in witness_rules.items():
        for left, right in comparisons:
            if left in realized and right in realized:
                available[key] = (left, right)
                break
    disjoint = disjoint_pairs(available)
    example = None
    if disjoint:
        selected = [next(key for key in sorted(available) if key[1:] == edge) for edge in disjoint[0]]
        out = list(bodies)
        for key in selected:
            for panel, order in available[key]:
                index, trail = realized[panel, order]
                lo, hi = runs[panel][index]
                out[panel] = bodies[panel][:lo] + trail + bodies[panel][hi:]
        packet = tuple(out)
        reference.verify(packet)
        assert all(key in grouped_and_replayed(packet, starts, direct_starts) for key in selected)
        example = {
            "keys": selected,
            "legs": [{"panel": panel, "order": order, "run": runs[panel][realized[panel, order][0]],
                      "trail": realized[panel, order][1]}
                     for key in selected for panel, order in available[key]],
        }
    return {"possible_keys": sorted(available), "disjoint_pairings": disjoint, "example": example}


def eye():
    masks, runs = maximal_runs()
    starts = run_starts(runs)
    direct_starts = physical_starts(w056.LENGTHS)
    bodies = w056.read_eye_bodies()
    initial = grouped_and_replayed(bodies, starts, direct_starts)
    ref = Reference(bodies, masks, runs)
    exact_graph = support(bodies, runs, starts, direct_starts, ref)
    stream = rng("unordered-eye")
    values, trials = [], []
    exceptions = []
    identities = 0
    disjoint = 0
    for _ in range(399):
        try:
            packet, proposals = ref.draw(stream)
        except Exhausted as exc:
            exceptions.append(str(exc))
            break
        ref.verify(packet)
        found = grouped_and_replayed(packet, starts, direct_starts)
        assert found.keys() <= set(map(tuple, exact_graph["possible_keys"]))
        values.append(len(found))
        trials.extend(proposals)
        identities += packet == bodies
        disjoint += bool(disjoint_pairs(found))
    result = {"graph": exact_graph, "completed_draws": len(values), "complete": len(values) == 399,
              "cap": exceptions, "identity_packets": identities, "reference_disjoint": disjoint,
              "run_proposals": sum(trials), "max_proposals_per_run": max(trials, default=0)}
    if result["complete"]:
        result["screen"] = assess(initial, values)
    return result


def controls():
    masks, runs = maximal_runs()
    starts = run_starts(runs)
    direct_starts = physical_starts(w056.LENGTHS)
    rows = []
    for case in range(24):
        bodies, nominations = plant(case, masks, runs)
        maps, _ = relabel_controls(bodies, starts, nominations, case)
        partner = relabel(bodies, maps)
        verify_control(bodies, partner, maps, starts, masks, runs)
        reference = Reference(bodies, masks, runs)
        matched_reference = Reference(partner, masks, runs)
        plant_matches = grouped_and_replayed(bodies, starts, direct_starts)
        partner_matches = grouped_and_replayed(partner, starts, direct_starts)
        scores, partner_scores = [], []
        attempts = []
        stream = rng("unordered-reference", case)
        try:
            for index in range(99):
                sample, count = reference.draw(stream)
                attempts.extend(count)
                matched = relabel(sample, maps)
                reference.verify(sample)
                matched_reference.verify(matched)
                if index == 0:
                    scores.append(len(grouped_and_replayed(sample, starts, direct_starts)))
                    partner_scores.append(len(grouped_and_replayed(matched, starts, direct_starts)))
                else:
                    scores.append(len(w056.scan(sample, {3: starts})[0][3]))
                    partner_scores.append(len(w056.scan(matched, {3: starts})[0][3]))
        except Exhausted as exc:
            rows.append({"case": case, "complete": False, "cap": str(exc), "draws": len(scores)})
            continue
        rows.append({"case": case, "complete": True, "plant": assess(plant_matches, scores),
                     "control": assess(partner_matches, partner_scores), "proposals": sum(attempts),
                     "max_proposals": max(attempts)})
    whole = [row for row in rows if row["complete"]]
    return {"cases": rows, "complete_cases": len(whole),
            "detections": {arm: sum(row[arm]["detected"] for row in whole) for arm in ("plant", "control")}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("audit", "eye", "controls"))
    args = parser.parse_args()
    started = timestamp()
    clock = perf_counter()
    result = {"audit": audit, "eye": eye, "controls": controls}[args.stage]()
    result.update(started_utc=started, finished_utc=timestamp(), elapsed_seconds=perf_counter() - clock)
    dump(f"unordered_{args.stage}.json", result)
    print(args.stage, {k: result[k] for k in ("elapsed_seconds", "completed_draws", "complete_cases",
                                              "reference_disjoint", "detections") if k in result})


if __name__ == "__main__":
    main()
