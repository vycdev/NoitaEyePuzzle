"""Check joint source-prefix compatibility without assigning a source or chart."""

import json
import random
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
from time import perf_counter, process_time

import replay
from source_masks import MARKER, OUTPUT as MASK_RECEIPT, PLANT_SEARCH, equalities, marker_pattern
from trial import ALPHABET, LENGTHS, NAMES, ROOT, eye_bodies, sha256, source_texts

OUTPUT = ROOT / "results/work/W238/source_openings.json"
TINY_SEED = 20261204240


def common_length(first, second):
    return next((i for i, (a, b) in enumerate(zip(first, second)) if a != b),
                min(len(first), len(second)))


def relationships(wires):
    pairs = [(i, j, common_length(wires[i], wires[j]))
             for i, j in combinations(range(len(wires)), 2)]
    return sorted(pairs, key=lambda row: -row[2])


def max_depths(wires, pairs):
    depths = [0] * len(wires)
    for i, j, depth in pairs:
        depths[i] = max(depths[i], depth)
        depths[j] = max(depths[j], depth)
    return depths


def branches(wires, panels):
    first = panels[0]
    depth = min(common_length(wires[first], wires[panel]) for panel in panels)
    children = {}
    for panel in panels:
        if len(wires[panel]) == depth:
            branch = ("end", panel)
        else:
            branch = ("glyph", wires[panel][depth])
        children.setdefault(branch, []).append(panel)
    return depth, list(children.values())


def tree_feasible(wires, domains):
    def visit(panels, parent_depth):
        if len(panels) == 1:
            return {prefix[:parent_depth] for prefix in domains[panels[0]]}
        depth, split = branches(wires, panels)
        assert len(split) > 1
        shared = visit(split[0], depth)
        for child in split[1:]:
            if not shared:
                break
            shared.intersection_update(visit(child, depth))
        return {prefix[:parent_depth] for prefix in shared}

    panels = list(range(len(wires)))
    root_depth, _ = branches(wires, panels)
    return visit(panels, root_depth)


def pairwise_feasible(domains, pairs):
    current = [set(domain) for domain in domains]
    if not all(current):
        return set()
    changed = True
    while changed:
        changed = False
        for i, j, depth in pairs:
            if depth == 0:
                continue
            left, right = current[i], current[j]
            shared = {text[:depth] for text in left}.intersection(text[:depth] for text in right)
            if not shared:
                return set()
            next_left = {text for text in left if text[:depth] in shared}
            next_right = {text for text in right if text[:depth] in shared}
            changed |= len(left) != len(next_left) or len(right) != len(next_right)
            current[i], current[j] = next_left, next_right
    root_depth = min(depth for _, _, depth in pairs)
    return {text[:root_depth] for text in current[0]}


def resolve(wires, domains, pairs):
    tree = tree_feasible(wires, domains)
    assert tree == pairwise_feasible(domains, pairs)
    return tree


def tiny_controls():
    branch = [(0, 1, 2), (0, 1, 3), (0, 4, 5)]
    masks = [(0, 1), (0, 1, 3), (0, 1, 3, 4)]
    cases = [
        (branch, [{"ABX", "ABY"}, {"ABQ", "DEZ"}, {"AKT", "ZLM"}], {"A"}),
        (branch, [{"ABX", "ABY"}, {"ACQ", "DEZ"}, {"AKT", "ZLM"}], set()),
        (masks, [{"AB", "DE"}, {"ABX", "DEF"}, {"ABXY", "DEGH"}], {"AB"}),
    ]
    for wires, domains, expected in cases:
        assert resolve(wires, domains, relationships(wires)) == expected

    rng = random.Random(TINY_SEED)
    for _ in range(96):
        wires = [tuple(rng.randrange(3) for _ in range(rng.randrange(2, 6))) for _ in range(5)]
        domains = [
            {"".join(rng.choice("ABC") for _ in wire) for _ in range(rng.randrange(1, 5))}
            for wire in wires
        ]
        pairs = relationships(wires)
        root_depth = min(depth for _, _, depth in pairs)
        exact = {chosen[0][:root_depth] for chosen in product(*domains)
                 if all(chosen[i][:depth] == chosen[j][:depth] for i, j, depth in pairs)}
        assert resolve(wires, domains, pairs) == exact
    return len(cases) + 96


def prefix_library(stream):
    values = equalities(stream)

    @lru_cache(maxsize=None)
    def prefixes(mask, depth):
        result = set()
        count = 0
        offset = values.find(mask)
        while offset >= 0:
            count += 1
            result.add(stream[offset:offset + depth])
            offset = values.find(mask, offset + 1)
        return result, count

    return prefixes


def test_plants(stream, parameters, prefixes):
    results = []
    for row in parameters["panels"][0]["control_windows"]:
        first = row["offset"]
        for offset in range(first, first + PLANT_SEARCH):
            candidate = stream[offset:offset + max(LENGTHS)]
            pattern = equalities(candidate)
            if b"\x01\x01" not in pattern and b"\x01" in pattern[:min(LENGTHS) - 1]:
                break
        else:
            raise RuntimeError(f"No common-opening plant in {PLANT_SEARCH} starts at {first}")
        plaintexts = [candidate[:length] for length in LENGTHS]
        wires = [replay.encode(text, ALPHABET, "", (MARKER,)) for text in plaintexts]
        pairs = relationships(wires)
        depths = max_depths(wires, pairs)
        domains = [prefixes(marker_pattern(wire, MARKER), depth)[0] for wire, depth in zip(wires, depths)]
        assert all(text[:depth] in domain for text, depth, domain in zip(plaintexts, depths, domains))
        root = min(depth for _, _, depth in pairs)
        assert candidate[:root] in resolve(wires, domains, pairs)
        results.append({"offset": offset, "held_bodies": len(wires), "root_length": root})
    return results


def main():
    start, cpu = perf_counter(), process_time()
    tiny = tiny_controls()
    _, wires, _ = eye_bodies()
    pairs = relationships(wires)
    depths = max_depths(wires, pairs)
    mask_data = json.loads(MASK_RECEIPT.read_text(encoding="utf-8"))
    streams = source_texts()
    arms = []
    for parameters in mask_data["arms"]:
        language, view = parameters["language"], parameters["view"]
        spaced = streams[language]
        stream = spaced if view == "collapsed spaces" else spaced.replace(" ", "")
        prefixes = prefix_library(stream)
        plants = test_plants(stream, parameters, prefixes)
        candidates = parameters["joint_survivors_passing_grammar"]
        number_surviving = 0
        rank_82_survives = False
        for rank in candidates:
            domains = []
            for wire, depth, record in zip(wires, depths, parameters["panels"]):
                mask = marker_pattern(wire, rank)
                domain, count = prefixes(mask, depth)
                assert count == record["eye_counts_by_rank"][rank] and domain
                domains.append(domain)
            feasible = bool(resolve(wires, domains, pairs))
            number_surviving += feasible
            if rank == MARKER:
                rank_82_survives = feasible
        arms.append({
            "language": language, "view": view, "candidates": len(candidates),
            "surviving": number_surviving, "rank_82_survives": rank_82_survives,
            "known_marker_plants": plants,
        })
        prefixes.cache_clear()
    receipt = {
        "script_sha256": sha256(Path(__file__).read_bytes()), "tiny_cases": tiny,
        "body_pair_prefix_lengths": [[NAMES[i], NAMES[j], depth] for i, j, depth in pairs],
        "maximum_prefix_length_by_body": dict(zip(NAMES, depths)), "arms": arms,
        "wall_seconds": perf_counter() - start, "cpu_seconds": process_time() - cpu,
    }
    OUTPUT.write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="utf-8")
    for arm in arms:
        print({key: value for key, value in arm.items() if key != "known_marker_plants"})
    print(receipt["wall_seconds"])


if __name__ == "__main__":
    main()
