"""Complete partial glyph maps to the exact single-fork cycle inventories."""

from collections import Counter
from hashlib import sha256
from itertools import combinations, permutations
import json
from math import comb
from pathlib import Path
from time import perf_counter

import replay
from screen import (
    BOOKS, FINAL, ORDER, OUT, VERTICES, WIDTHS, WINDOW, compose, decompose,
    edge_permutation, emit, packet, read_runes, relative, rng, save, transposition,
    witnessed_map,
)


INVENTORIES = ("identity", "two", "three")
MATCHED = ("equal-swaps", "equal-support")


def allowed(vertices, padding):
    size = comb(vertices, 2) + padding
    two_fixed = comb(vertices - 4, 2) + 2 + padding
    three_fixed = comb(vertices - 3, 2) + padding
    return {
        "identity": (1, size, 0),
        "two": (2, two_fixed, (size - two_fixed) // 2),
        "three": (3, three_fixed, (size - three_fixed) // 3),
    }


def complete(arrows, size, inventory):
    """Return one concrete completion per admissible inventory and reasons for rejection."""
    paths, cycles = decompose(arrows)
    closed_counts = Counter(map(len, cycles))
    isolated = set(range(size)) - arrows.keys() - set(arrows.values())
    accepted = {}
    rejected = {}
    for name, (length, fixed, moved_cycles) in inventory.items():
        reasons = []
        if any(c not in (1, length) for c in closed_counts):
            reasons.append("forbidden_closed_cycle")
        if any(len(path) > length for path in paths):
            reasons.append("open_path_too_long")
        if closed_counts[1] > fixed:
            reasons.append("too_many_loops")
        required = len(paths) + (closed_counts[length] if length > 1 else 0)
        if required > moved_cycles:
            reasons.append("too_many_moved_components")
        if reasons:
            rejected[name] = reasons
            continue
        available = iter(sorted(isolated))
        full = dict(arrows)
        for path in paths:
            closed = path + [next(available) for _ in range(length - len(path))]
            for a, b in zip(closed, closed[1:] + closed[:1]):
                full[a] = b
        for _ in range(fixed - closed_counts[1]):
            label = next(available)
            full[label] = label
        for _ in range(moved_cycles - required):
            fresh = [next(available) for _ in range(length)]
            for a, b in zip(fresh, fresh[1:] + fresh[:1]):
                full[a] = b
        assert next(available, None) is None and len(full) == size
        accepted[name] = tuple(full[i] for i in range(size))
    return accepted, rejected


def shape_by_powers(full, inventory):
    """Use direct powers and mass, independent of the path decomposition."""
    fixed = sum(i == j for i, j in enumerate(full))
    names = []
    for name, (length, required_fixed, _) in inventory.items():
        if fixed != required_fixed:
            continue
        power = full
        for _ in range(length - 1):
            power = tuple(full[i] for i in power)
        if all(i == j for i, j in enumerate(power)):
            names.append(name)
    return names


def check_completion(partial, inventory, accepted):
    for name, full in accepted.items():
        assert sorted(full) == list(range(len(full)))
        assert all(full[i] == j for i, j in partial.items())
        assert shape_by_powers(full, inventory) == [name]


def check_tiny():
    size = 7
    inventory = allowed(4, 1)
    domains = [d for width in range(size + 1) for d in combinations(range(size), width)]
    projected = {}
    for full in permutations(range(size)):
        names = set(shape_by_powers(full, inventory))
        for domain in domains:
            mask = tuple((index, full[index]) for index in domain)
            projected.setdefault(mask, set()).update(names)
    counts = Counter()
    for mask, expected in projected.items():
        partial = dict(mask)
        got, _ = complete(partial, size, inventory)
        assert got.keys() == expected
        check_completion(partial, inventory, got)
        counts["partial_maps"] += 1
        counts["admitted" if got else "obstructed"] += 1
        counts["extension_witnesses"] += len(got)
    return counts


def tape_to_map(tape):
    images = list(range(ORDER))
    for i, j in tape:
        images[i], images[j] = images[j], images[i]
    return tuple(images)


def as_fisher_yates(images):
    """Represent an arbitrary action as a physical swap tape for the independent decoder."""
    assert sorted(images) == list(range(ORDER))
    deck = list(range(ORDER))
    tape = []
    for i in range(ORDER - 1, 0, -1):
        j = deck.index(images[i], 0, i + 1)
        tape.append((i, j))
        deck[i], deck[j] = deck[j], deck[i]
    assert tuple(deck) == images
    return tape


def random_derangement(support, generator):
    images = list(range(ORDER))
    if support:
        while True:
            moved = generator.sample(support, len(support))
            if all(a != b for a, b in zip(support, moved)):
                break
        for a, b in zip(support, moved):
            images[a] = b
    return tuple(images)


def physical_controls(case, cohort):
    key = case["key"]
    language, rune = case["language"], case["rune"]
    left = case["left"]
    right = case["arms"]["single"]["source"]
    donor = right[FINAL]
    shared = tape_to_map(key["shared_swap_tape"])
    edge_actions = {
        letter: edge_permutation(VERTICES, transposition(VERTICES, swap), 5)
        for letter, swap in key["vertex_swaps"].items()
    }
    original = edge_actions[left[FINAL]]
    single_rel = compose(edge_actions[donor], original)
    support = [i for i, j in enumerate(single_rel) if i != j]
    slots = rng(language, rune, "equal-swaps", cohort).sample(range(ORDER), 22)
    sparse_tape = list(zip(slots[::2], slots[1::2]))
    sparse = tape_to_map(sparse_tape)
    deranged = random_derangement(support, rng(language, rune, "equal-support", cohort))
    actions = {letter: compose(shared, move) for letter, move in edge_actions.items()}
    left_outputs, left_frames = emit(left, key, actions)
    assert left_outputs == case["left_outputs"]
    original_support = {
        i for i, j in enumerate(case["arms"]["single"]["oracle_map"]) if i != j
    }
    for kind, alt in zip(MATCHED, (sparse, compose(deranged, original))):
        outputs, frames = emit(right, key, {**actions, donor: compose(shared, alt)})
        decoded, replayed = replay.receive(outputs, key, donor, as_fisher_yates(alt))
        assert decoded == right and replayed == [list(frame) for frame in frames]
        oracle = relative(left_frames[WINDOW], frames[WINDOW])
        traced = []
        for i in range(WINDOW, len(left)):
            site = left_frames[i].index(left_outputs[i])
            assert site == frames[i].index(outputs[i])
            assert relative(left_frames[i], frames[i]) == oracle
            traced.append((i, site, left_outputs[i], outputs[i]))
        oracle_rows = [
            (WINDOW, i, a, b)
            for i, (a, b) in enumerate(zip(left_frames[WINDOW], frames[WINDOW]))
        ]
        fixed = witnessed_map(traced)
        full = witnessed_map(oracle_rows)
        replay.check_view(json.loads(json.dumps(fixed)), traced)
        replay.check_view(json.loads(json.dumps(full)), oracle_rows)
        if kind == "equal-swaps":
            action_rows = [(FINAL, i, i, j) for i, j in enumerate(alt)]
            _, paths, cycles, _ = replay.classify(action_rows)
            assert not paths and cycles == {"1": 61, "2": 11}
        else:
            assert {i for i, j in enumerate(oracle) if i != j} == original_support
            original_outputs = case["arms"]["single"]["outputs"]
            assert all((a == b) == (a == original_outputs[i]) for i, _, a, b in traced)
        case["arms"][kind] = {
            "source": right, "outputs": outputs, "oracle_map": oracle,
            "fixed": fixed, "oracle": full,
        }


def grade(case, inventory):
    answers = {}
    for arm, view in case["arms"].items():
        fixed = dict(zip(case["left_outputs"][WINDOW:], view["outputs"][WINDOW:]))
        assert len(fixed) == view["fixed"]["distinct"]
        full = dict(enumerate(view["oracle_map"]))
        assert all(full[i] == j for i, j in fixed.items())
        answers[arm] = {}
        for mode, arrows in (("fixed", fixed), ("oracle", full)):
            accepted, rejected = complete(arrows, ORDER, inventory)
            check_completion(arrows, inventory, accepted)
            primary = sorted(view[mode]["witnesses"])
            assert not primary or not accepted
            if mode == "oracle":
                assert accepted.keys() == set(shape_by_powers(view["oracle_map"], inventory))
            answers[arm][mode] = {
                "admissible": sorted(accepted), "primary": primary, "rejected": rejected,
            }
        assert set(answers[arm]["oracle"]["admissible"]) <= set(answers[arm]["fixed"]["admissible"])
        answers[arm]["oracle_map"] = view["oracle_map"]
        answers[arm]["moved_observed"] = sum(i != j for i, j in fixed.items())
        answers[arm]["observed_targets"] = view["outputs"][WINDOW:]
    return {
        **{key: case[key] for key in ("language", "rune", "offset", "width")},
        "quarter": case.get("quarter"), "disclosed_left": case["left_outputs"][WINDOW:],
        "answers": answers,
    }


def summarize(grades):
    summary = {}
    for arm in grades[0]["answers"]:
        totals = Counter()
        for case in grades:
            outcomes = case["answers"][arm]
            for mode in ("fixed", "oracle"):
                verdict = outcomes[mode]
                if verdict["primary"]:
                    totals[f"{mode}_primary"] += 1
                if not verdict["admissible"]:
                    totals[f"{mode}_exact"] += 1
                    totals[f"{mode}_exact_{case['language']}"] += 1
            if outcomes["fixed"]["admissible"] and not outcomes["oracle"]["admissible"]:
                totals["exact_oracle_only"] += 1
        summary[arm] = dict(totals)
    return summary


def main():
    started = perf_counter()
    inventory = allowed(VERTICES, 5)
    tiny = check_tiny()
    tiny_seconds = perf_counter() - started
    original = (OUT / "main.json").read_bytes()
    cases = json.loads(original)["cases"]
    original_grades = [grade(case, inventory) for case in cases]
    fresh_grades = []
    audit = Counter()
    source_hashes = {}
    for language in BOOKS:
        runes, source_hashes[language] = read_runes(language)
        for rune in range(34, 50):
            verse = runes[rune]
            for quarter in range(4):
                low = quarter * len(verse) // 4
                high = (quarter + 1) * len(verse) // 4
                cohort = f"inventory/{quarter}"
                width = WIDTHS[((rune - 34) * 4 + quarter) % len(WIDTHS)]
                case = packet(language, rune, verse[low:high], width, cohort)
                case["offset"] += low
                case["quarter"] = quarter
                assert low <= case["offset"] and case["offset"] + WINDOW + width <= high
                assert case["left"] == verse[case["offset"]:case["offset"] + WINDOW + width]
                audit.update(replay.check_packets([json.loads(json.dumps(case))]))
                physical_controls(case, cohort)
                fresh_grades.append(grade(case, inventory))
                audit["matched_packets"] += 2
    assert len(fresh_grades) == 128
    assert all(row["answers"]["single"]["fixed"]["admissible"] and
               row["answers"]["single"]["oracle"]["admissible"] for row in fresh_grades)
    summary = {
        "source_sha256": source_hashes,
        "original_receipt_sha256": sha256(original).hexdigest(),
        "script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "tiny": tiny, "tiny_seconds": tiny_seconds, "audit": audit,
        "original": summarize(original_grades), "fresh": summarize(fresh_grades),
        "seconds_before_write": perf_counter() - started,
    }
    save("inventory.json", {**summary, "original_cases": original_grades, "fresh_cases": fresh_grades})
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
