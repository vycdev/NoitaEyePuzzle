"""Exhaust the surviving atlas-window subsets without constructing a chart."""

import json
import time
from collections import Counter
from itertools import combinations

import copies
import followups
import orbit
import qualify
import torus
import trial


def ceiling(primary, independent, keys):
    visited = 0

    def reject(included):
        nonlocal visited
        visited += 1
        result = copies.find_witness(primary, included) is not None
        assert result == copies.independently_reject(independent, included)
        return result

    singles = [key for key in keys if reject({key})]
    feasible = [key for key in keys if key not in singles]
    layers = []
    for size in range(len(feasible), -1, -1):
        survivors = []
        examined = 0
        for chosen in combinations(feasible, size):
            examined += 1
            if not reject(set(chosen)):
                survivors.append(chosen)
        layers.append({"size": size, "candidates": examined, "compatible": len(survivors)})
        if survivors:
            return {"isolated_contradictions": singles, "maximum": size,
                    "maximizers": survivors, "layers": layers, "replayed_subsets": visited}
    raise AssertionError("the empty subset has no constraints")


def fixture():
    def edge(key, source, target):
        return copies.Edge(copies.Pair(key, ("east1", 0), ("west1", 1)), source, target)

    groups = {copies.IDENTITY: [edge("E", 0, 1)]}
    for step, (a, b) in enumerate(("AB", "BC", "CD", "AD"), 1):
        rotate = tuple((rank + step) % 83 for rank in copies.IDENTITY)
        groups[rotate] = [edge(a, 0, 1), edge(b, 0, 2)]
    rotate = tuple((rank + 5) % 83 for rank in copies.IDENTITY)
    groups[rotate] = [edge("A", 0, 1), edge("C", 1, 0)]
    tiny = ceiling(groups, groups, "ABCDE")
    assert tiny["maximum"] == 2 and tiny["maximizers"] == [("B", "D")]
    return tiny


def validate(sequences, physical, setting, passages):
    primary = copies.orbit_groups(sequences, setting, passages)
    independent = copies.walked_groups(physical, setting, passages)
    assert {p: Counter(rows) for p, rows in primary.items()} == {p: Counter(rows) for p, rows in independent.items()}
    result = ceiling(primary, independent, passages)
    result["maximizer_unique_pairs"] = [len({
        tuple(sorted((pair.left, pair.right))) for key in subset for pair in passages[key]
    }) for subset in result["maximizers"]]
    return result


def validate_plants(passages):
    sources, _ = qualify.source_texts()
    count = 0
    for index, setting in enumerate(torus.PRIMARY):
        source = {}
        for b, (name, length) in enumerate(zip(trial.NAMES, qualify.LENGTHS)):
            text = sources["FI" if (index + b) % 2 == 0 else "EN"]
            start = 211 * index + 137 * b
            source[name] = text[start:start + length]
        truth = copies.connect_copies(source, passages)
        sequences = {
            name: [110] + orbit.encode(text, name.startswith("west"), setting.layout,
                                         setting.swap_west, setting.sign, setting.axis, copies.IDENTITY)
            for name, text in truth.items()
        }
        result = validate(sequences, sequences, setting, passages)
        assert result["maximum"] == 18 and len(result["maximizers"]) == 1
        count += 1
    return count


def main():
    start = time.monotonic()
    passages = copies.windows()
    controls = {"tiny": fixture(), "exact_copy_packets": validate_plants(passages)}
    sequences, _, _, pins = trial.read_inputs()
    physical = followups.physical_sequences()
    assert physical == sequences
    prior = json.loads((trial.RESULTS / "copy_transport.json").read_bytes())
    assert prior["atlas_sha256"] == trial.digest(copies.ATLAS.read_bytes())
    eye = {}
    for setting in torus.PRIMARY:
        result = validate(sequences, physical, setting, passages)
        named = prior["unknown_common_chart_certificates"][setting.label]["first_witness_by_subset"]
        assert {k[5:] for k, v in named.items() if k.startswith("only ") and v is not None} == set(
            result["isolated_contradictions"]
        )
        eye[setting.label] = result
    trial.save_json(trial.RESULTS / "copy_ceiling.json", {"controls": controls, "input_sha256": pins, "eye": eye})
    print(f"Copy ceiling runtime {time.monotonic() - start:.3f}s")


if __name__ == "__main__":
    main()
