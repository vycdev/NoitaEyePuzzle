"""Check whether allowed opening recolors can ever improve every comparison."""

import itertools
import json
import time
from collections import defaultdict
from dataclasses import dataclass

import geometry
import replay
import screen

CAP = 100_000


@dataclass(frozen=True)
class Profile:
    pair: tuple
    arrow: tuple
    pins: frozenset
    bans: frozenset
    exclusive: int


def support(left, right, retained):
    return left & retained == right & retained and len(left & retained) >= 2


def profiles_for(graph, packet, pairs, slot, rivals):
    selected_sites = frozenset(screen.coordinates(slot))
    rival_sites = [frozenset(screen.coordinates(candidate)) for candidate in rivals]
    all_sites = sorted(selected_sites.union(*rival_sites))
    possible, unresolved = set(), set()
    for a, b in pairs:
        observations = {(packet[a][index], packet[b][index]) for index in screen.CHECK}
        for x, y in sorted(observations):
            if any((u == x or v == y) and (u, v) != (x, y) for u, v in observations):
                continue
            left = geometry.endpoint_options(graph, packet, a, all_sites, x)
            right = geometry.endpoint_options(graph, packet, b, all_sites, y)
            for (p, (lp, lb)), (q, (rp, rb)) in itertools.product(left.items(), right.items()):
                if not support(p, q, selected_sites):
                    continue
                exclusive = sum(1 << i for i, sites in enumerate(rival_sites) if not support(p, q, sites))
                pins, bans = frozenset(lp + rp), frozenset(lb + rb)
                status, _ = graph.label(sorted(pins), sorted(bans))
                row = Profile((a, b), (x, y), pins, bans, exclusive)
                if status == "possible":
                    possible.add(row)
                elif status == "unknown":
                    unresolved.add(row)
    return possible, unresolved


def raw_options(row, sites, label):
    """Enumerate possible clock masks using only this row's equality partition."""
    occupied = {index for index in sites if index >= 24 and row[index] == label}
    masks = []
    for group in {None, *(row[index] for index in sites if index < 24)}:
        positions = [index for index in sites if index < 24 and row[index] == group]
        masks.append(occupied.union(positions))
    return masks


def row_relaxed_bounds(packet, pairs, slot, rivals):
    """An independent upper bound that drops all cross-panel coloring constraints."""
    active = set(replay.locations(slot))
    alternatives = [set(replay.locations(candidate)) for candidate in rivals]
    union = sorted(active.union(*alternatives))
    coverage = [set() for _ in rivals]
    clean = set()
    for a, b in pairs:
        left, right = packet[a], packet[b]
        by_left, by_right = defaultdict(set), defaultdict(set)
        for t in range(27, 40):
            by_left[left[t]].add(right[t])
            by_right[right[t]].add(left[t])
        for x, right_endpoints in by_left.items():
            if len(right_endpoints) != 1:
                continue
            y = next(iter(right_endpoints))
            if by_right[y] != {x}:
                continue
            for source in raw_options(left, union, x):
                for target in raw_options(right, union, y):
                    retained = source.intersection(active)
                    if len(retained) < 2 or retained != target.intersection(active):
                        continue
                    clean.add((x, y))
                    for i, alternative in enumerate(alternatives):
                        sites = source.intersection(alternative)
                        if len(sites) < 2 or sites != target.intersection(alternative):
                            coverage[i].add((x, y))
    return len(clean), list(map(len, coverage))


def sort_profile(p):
    return p.arrow, p.pair, p.exclusive, sorted(p.pins), sorted(p.bans)


def combine_profiles(graph, profiles, n_rivals):
    profiles = sorted(profiles, key=sort_profile)
    everyone = (1 << n_rivals) - 1
    visited = set()
    incomplete = False

    def extend(pins, bans, distinct, bits, trail):
        nonlocal incomplete
        key = (pins, bans, distinct, bits)
        if key in visited:
            return None
        if len(visited) >= CAP:
            incomplete = True
            return None
        visited.add(key)
        status, colors = graph.label(sorted(pins), sorted(bans))
        if status != "possible":
            if status == "unknown":
                incomplete = True
            return None
        if bits == everyone and len(distinct) >= 3:
            return colors, trail
        required = [
            [p for p in profiles if p.exclusive & (1 << i)]
            for i in range(n_rivals) if not bits & (1 << i)
        ]
        if len(distinct) < 3:
            required.append([p for p in profiles if p.arrow not in distinct])
        for row in min(required, key=len):
            found = extend(pins | row.pins, bans | row.bans, distinct | {row.arrow},
                           bits | row.exclusive, (*trail, row))
            if found:
                return found
            if len(visited) >= CAP:
                incomplete = True
                break
        return None

    witness = extend(frozenset(), frozenset(), frozenset(), 0, ())
    return witness, len(visited), incomplete


def verdict(packet, law, slot, grouped):
    records, witnesses = [], []
    pairs = screen.fork_eligible(law.depths, screen.TEST_PAIRS, slot)
    alternatives = [(0, 0), *((start, slot[1]) for start in range(1, 5) if start != slot[0])]
    loose, loose_per_rival = row_relaxed_bounds(packet, pairs, slot, alternatives)
    for equalities, edges in grouped.items():
        graph = geometry.ConstraintGraph.from_equalities(packet, law, equalities)
        status, _ = graph.label()
        if status == "unknown":
            records.append({"status": "unknown", "raw_requests": len(edges), "example_edges": edges[0]})
        if status != "possible":
            continue
        profiles, unresolved = profiles_for(graph, packet, pairs, slot, alternatives)
        hypotheses = profiles | unresolved
        distinct = {p.arrow for p in hypotheses}
        exclusives = [{p.arrow for p in hypotheses if p.exclusive & (1 << i)} for i in range(len(alternatives))]
        assert len(distinct) <= loose and all(len(p) <= q for p, q in zip(exclusives, loose_per_rival))
        row = {"raw_requests": len(edges), "example_edges": edges[0], "possible_profiles": len(profiles),
               "unresolved_profiles": len(unresolved), "clean_arrow_upper_bound": len(distinct),
               "exclusive_arrow_upper_bounds": list(map(len, exclusives))}
        if len(distinct) < 3 or not all(exclusives):
            row["status"] = "impossible"
            row["obstructing_comparisons"] = [s for s, p in zip(alternatives, exclusives) if not p]
        else:
            solution, n, incomplete = combine_profiles(graph, hypotheses, len(alternatives))
            row["searched_constraint_states"] = n
            row["status"] = "unknown" if incomplete else "impossible"
            if solution:
                colors, trail = solution
                opening = graph.opening(colors)
                geometry.verify_witness(packet, opening, edges[0], slot)
                recast = [prefix + list(row[24:]) for prefix, row in zip(opening, packet)]
                for profile in trail:
                    candidate = replay.transfer(recast, [profile.pair], slot)
                    assert profile.arrow in candidate["distinct_correct"]
                    for i, alternative in enumerate(alternatives):
                        if profile.exclusive & (1 << i):
                            rival = replay.transfer(recast, [profile.pair], alternative)
                            assert profile.arrow not in rival["distinct_correct"]
                observed = replay.evaluate(recast)
                row["status"] = "necessary_conditions_possible"
                row["witness_full_call"] = observed["call"] and observed["slot"] == slot
                row["witness_selected"] = observed["slot"]
                witnesses.append({"edges": edges[0], "slot": slot, "opening": opening})
        records.append(row)
    return {"slot": slot, "comparisons": alternatives, "independent_row_relaxed_clean_upper": loose,
            "independent_row_relaxed_exclusive_upper": loose_per_rival, "request_classes": records}, witnesses


def main():
    started = time.monotonic()
    packet = replay.physical_bodies()
    law = screen.OpeningNull(packet)
    rows, stored = [], []
    for slot in screen.MENU:
        grouped = defaultdict(list)
        for constraints, edges in geometry.legal_requests(law, slot):
            grouped[constraints].append(edges)
        row, witnesses = verdict(packet, law, slot, grouped)
        rows.append(row)
        stored.extend(witnesses)
        if row["request_classes"]:
            print(slot, row["independent_row_relaxed_exclusive_upper"], row["request_classes"])
    witness_path = screen.BULK / "dominance_witnesses.json"
    witness_path.write_text(json.dumps(stored, separators=(",", ":")) + "\n", encoding="utf-8")
    receipt = {"slots": rows, "elapsed_seconds": round(time.monotonic() - started, 3),
               "witness_bytes": witness_path.stat().st_size, "witness_sha256": screen.sha256(witness_path)}
    screen.as_json(screen.RESULTS / "dominance.json", receipt)
    print("elapsed seconds", receipt["elapsed_seconds"], flush=True)


if __name__ == "__main__":
    main()
