"""W254 bounded census, seeded controls, and independent word replay."""

import argparse
import hashlib
import itertools
import json
import random
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MAPS = ROOT / "results/passage_map_group_structure_20261029/MAPS.json"
ARCHIVE = ROOT / "results/affine_certificates_and_bombe_20261029/A_AFFINE.json"
REPORT = ROOT / "notes/AFFINE_CERTIFICATES_AND_BOMBE_20261029.md"
HISTORICAL_SCAN = ROOT / "scripts/affine_certificates_20261029.cpp"
OUTPUT = ROOT / "results/work/W254"
BINARY = ROOT / "generated/work_W254/scan"
MENUS = {"A-E": (2, 8, 11, 14, 17), "W1-E2": (1, 2, 3, 4)}
CAP = 1200
DEPTH = 7
SEED = 20261203254


def save(name, value):
    (OUTPUT / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_archived():
    rows = json.loads(MAPS.read_text())
    assert [row["id"] for row in rows] == list(range(18))
    assert tuple(row["id"] for row in rows if row["ae"]) == MENUS["A-E"]
    assert tuple(row["id"] for row in rows if (row["i"], row["j"]) == (1, 2)) == MENUS["W1-E2"]
    maps = {}
    for row in rows:
        arrows = dict(row["arrows"])
        assert len(arrows) == len(row["arrows"]) == row["distinct"]
        assert len(set(arrows.values())) == len(arrows)
        assert all(0 <= label < 83 for pair in arrows.items() for label in pair)
        maps[row["id"]] = arrows
    return maps


def signed_maps(maps):
    signed = {}
    for index, arrows in sorted(maps.items()):
        signed[2 * index] = arrows
        signed[2 * index + 1] = {right: left for left, right in arrows.items()}
    return signed


def path_action(alphabet, signed, word):
    """Replay an individual word by independently tracing each initial label."""
    action = []
    for source in range(alphabet):
        target = source
        for letter in word:
            target = signed[letter].get(target)
            if target is None:
                break
        else:
            action.append([source, target])
    return action


def witness_points(action):
    fixed = [source for source, target in action if source == target]
    moved = [[source, target] for source, target in action if source != target]
    return len(fixed) >= 2 and bool(moved)


def check_witness(alphabet, maps, witness):
    word = witness["word"]
    assert word and all((left ^ 1) != right for left, right in zip(word, word[1:]))
    action = path_action(alphabet, signed_maps(maps), word)
    assert action == witness["action"] and witness_points(action), witness


def native(alphabet, maps, cap=CAP):
    stream = [f"{alphabet} {len(maps)}"]
    for index, arrows in sorted(maps.items()):
        stream.append(f"{index} {len(arrows)}")
        stream.extend(f"{x} {y}" for x, y in sorted(arrows.items()))
    run = subprocess.run(
        [str(BINARY), str(cap)], input="\n".join(stream) + "\n", text=True,
        capture_output=True, check=True,
    )
    result = json.loads(run.stdout)
    for layer in result["depths"]:
        if layer["first"] is not None:
            check_witness(alphabet, maps, layer["first"])
    return result


def empty_layers():
    return [
        {"depth": depth, "prefix_attempts": 0, "supported": 0, "obstructions": 0, "first": None}
        for depth in range(1, DEPTH + 1)
    ]


def record(layer, word, action):
    layer["supported"] += 1
    if witness_points(action):
        layer["obstructions"] += 1
        if layer["first"] is None:
            layer["first"] = {"word": list(word), "action": action}


def exhaustive_tiny(alphabet, maps):
    """Generate every reduced word, even if a shorter prefix had no arrows."""
    signed = signed_maps(maps)
    layers = empty_layers()
    start = time.process_time()

    def words(prefix, length):
        if len(prefix) == length:
            yield prefix
            return
        for letter in signed:
            if not prefix or prefix[-1] ^ 1 != letter:
                yield from words((*prefix, letter), length)

    for layer in layers:
        distinct = set()
        for word in words((), layer["depth"]):
            action = path_action(alphabet, signed, word)
            if len(word) == 1 or len(path_action(alphabet, signed, word[:-1])) >= 3:
                layer["prefix_attempts"] += 1
            if len(action) >= 3:
                distinct.add((word[-1], tuple(map(tuple, action))))
                record(layer, word, action)
        layer["distinct_states"] = len(distinct)
    return {
        "complete_length": DEPTH, "capped": False, "depths": layers,
        "cpu_seconds": time.process_time() - start,
    }


def independent_live(alphabet, maps, cap=CAP):
    """Propagate every supported prefix separately by dictionary composition."""
    start = time.process_time()
    signed = signed_maps(maps)
    layers = empty_layers()
    completed = 0
    attempts = 0

    def visit(prefix, action, depth, layer):
        nonlocal attempts
        for letter, edges in signed.items():
            if prefix and prefix[-1] ^ 1 == letter:
                continue
            attempts += 1
            if attempts % 256 == 0 and time.process_time() - start >= cap:
                raise TimeoutError
            product = [[x, edges[y]] for x, y in action if y in edges]
            if len(product) < 3:
                continue
            word = (*prefix, letter)
            if depth == 1:
                record(layer, word, product)
            else:
                visit(word, product, depth - 1, layer)

    identity = [[x, x] for x in range(alphabet)]
    for layer in layers:
        before = attempts
        try:
            visit((), identity, layer["depth"], layer)
        except TimeoutError:
            break
        if time.process_time() - start >= cap:
            break
        # Count extensions of the immediate previous prefix layer only.
        layer["prefix_attempts"] = (
            len(signed) if completed == 0 else layers[completed - 1]["supported"] * (len(signed) - 1)
        )
        layer["all_visited_transitions"] = attempts - before
        completed += 1
    return {
        "complete_length": completed, "capped": completed < DEPTH,
        "depths": layers[:completed], "cpu_seconds": time.process_time() - start,
    }


def compare(pruned, exhaustive, tiny=False):
    fields = ["prefix_attempts", "supported", "obstructions", "first"]
    if tiny:
        fields.append("distinct_states")
    for left, right in zip(pruned["depths"], exhaustive["depths"]):
        assert left["depth"] == right["depth"]
        for field in fields:
            assert left[field] == right[field], (left["depth"], field, left, right)


def affine_pair(rng, sizes, length):
    naming = rng.sample(range(83), 83)  # field value -> public label
    paths = (list(range(length + 1)), list(range(16, 17 + length)))
    protected = set(itertools.chain.from_iterable(paths))
    edge_sets = []
    coefficients = []
    for position, size in enumerate(sizes):
        a, b = (1, 1) if position == 0 else (rng.randrange(1, 83), rng.randrange(83))
        coefficients.append([a, b])
        initial = [x for path in paths for x in path[:-1]] if position == 0 else []
        eligible = [
            x for x in range(83)
            if x not in protected and (a * x + b) % 83 not in protected
        ]
        domain = initial + rng.sample(eligible, size - len(initial))
        edge_sets.append({naming[x]: naming[(a * x + b) % 83] for x in domain})
    clean = dict(enumerate(edge_sets))
    mutant = {i: dict(arrows) for i, arrows in clean.items()}
    mutant[0][naming[length - 1]] = naming[0]
    return clean, mutant, naming, coefficients


def tiny_fixtures(rng):
    fixtures = [
        (5, [[(x, x) for x in range(5)], [(x, (x + 1) % 5) for x in range(5)]]),
        (5, [[(x, (x + 1) % 5) for x in range(5)]] * 2),
        (7, [[(0, 0), (1, 1), (2, 3)], [(0, 4), (5, 6)]]),
        (7, [[(0, 1), (1, 0), (2, 3), (3, 4)], [(4, 5), (5, 6), (6, 4)]]),
        (7, [[(x, (2 * x + 1) % 7) for x in range(0, 7, 2)],
             [(x, (3 * x + 2) % 7) for x in range(1, 7)],
             [(x, x) for x in range(3)]]),
        (5, [[(0, 1), (1, 2), (2, 0)], [(0, 1), (1, 2), (2, 3)], [(3, 4)]]),
        (5, [[(0, 0), (1, 2)], [(4, 3)], []]),
        (7, [[(0, 1), (1, 2), (2, 0), (3, 4), (4, 5), (5, 6)], [(0, 0), (1, 1)]]),
    ]
    for alphabet, edge_sets in fixtures:
        naming = rng.sample(range(alphabet), alphabet)
        yield alphabet, {
            i: {naming[x]: naming[y] for x, y in arrows}
            for i, arrows in enumerate(edge_sets)
        }


def first_depth(result):
    return next((layer["depth"] for layer in result["depths"] if layer["obstructions"]), None)


def controls():
    archive = json.loads(MAPS.read_text())
    sizes = {row["id"]: row["distinct"] for row in archive}
    rng = random.Random(SEED)
    plants = []
    for menu, ids in MENUS.items():
        for case, length in enumerate((2, 3, 5, 7) * 2):
            clean, mutant, naming, coefficients = affine_pair(rng, [sizes[i] for i in ids], length)
            coordinate = {label: value for value, label in enumerate(naming)}
            for i, arrows in clean.items():
                a, b = coefficients[i]
                assert 1 <= a < 83 and all(
                    coordinate[y] == (a * coordinate[x] + b) % 83 for x, y in arrows.items()
                )
            clean_scan = native(83, clean)
            mutant_scan = native(83, mutant)
            assert clean_scan["complete_length"] == mutant_scan["complete_length"] == DEPTH
            assert first_depth(clean_scan) is None
            assert first_depth(mutant_scan) == length
            known_word = [0] * length
            action = path_action(83, signed_maps(mutant), known_word)
            check_witness(83, mutant, {"word": known_word, "action": action})
            assert dict(action)[naming[16]] == naming[16 + length]
            plants.append({
                "menu": menu, "case": case, "programmed_length": length,
                "naming": naming, "coefficients": coefficients, "clean": clean, "mutant": mutant,
                "clean_scan": clean_scan, "mutant_scan": mutant_scan,
            })
    tiny = []
    for case, (alphabet, maps) in enumerate(tiny_fixtures(rng)):
        pruned = native(alphabet, maps)
        oracle = exhaustive_tiny(alphabet, maps)
        assert pruned["complete_length"] == DEPTH
        compare(pruned, oracle, tiny=True)
        tiny.append({"case": case, "alphabet": alphabet, "maps": maps, "native": pruned, "oracle": oracle})
    save("controls.json", {"seed": SEED, "plants": plants, "tiny": tiny, "qualified": True})


def eye():
    qualification = json.loads((OUTPUT / "controls.json").read_text())
    assert qualification["qualified"] and qualification["seed"] == SEED
    maps = read_archived()
    prior = json.loads(ARCHIVE.read_text())
    assert prior["mode"] == "affine" and prior["scan"]["complete_length"] == 6
    assert all(prior["certificates"][menu] is None for menu in MENUS)
    check_witness(83, maps, prior["certificates"]["all18"])
    results = {}
    for menu in ("W1-E2", "A-E"):
        ids = MENUS[menu]
        selected = {i: maps[i] for i in ids}
        pruned = native(83, selected)
        independent = independent_live(83, selected)
        compare(pruned, independent)
        for layer in independent["depths"]:
            if layer["first"] is not None:
                check_witness(83, selected, layer["first"])
        results[menu] = {"ids": ids, "pruned": pruned, "independent": independent}
    save("bounded.json", {
        "cap_cpu_seconds_per_run": CAP, "results": results,
        "archived_all18_replayed": prior["certificates"]["all18"],
        "inputs_sha256": {
            str(path.relative_to(ROOT)): digest(path)
            for path in (MAPS, ARCHIVE, REPORT, HISTORICAL_SCAN)
        },
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eye"))
    stage = parser.parse_args().stage
    {"controls": controls, "eye": eye}[stage]()
