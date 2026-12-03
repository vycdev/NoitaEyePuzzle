"""Independent chronological enumeration and permutation replay for W108."""

from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import signal
from time import perf_counter


P = 83
ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W108"
SEAL = ROOT / "generated/work_W108/baseline_predictions.json"
BASELINE = RESULTS / "baseline.json"
TRAIN = 24


@dataclass(frozen=True)
class Trace:
    actions: tuple
    glyphs: tuple

    @property
    def training(self):
        return self.actions[:len(self.glyphs) - 1]

    @property
    def holdout(self):
        return self.actions[len(self.glyphs) - 1:]

    @property
    def support(self):
        return set(self.glyphs)


@dataclass(frozen=True)
class Key:
    coords: dict
    offsets: dict


def bind(names, coordinates, glyph, value):
    if glyph in coordinates:
        return coordinates[glyph] == value
    if value in names:
        return False
    coordinates[glyph] = value
    names[value] = glyph
    return True


def walk(trace, slopes, offsets, first, shared=None):
    coordinates = dict(shared or {})
    names = {x: glyph for glyph, x in coordinates.items()}
    state = first
    if not bind(names, coordinates, trace.glyphs[0], state):
        return None
    for action, glyph in zip(trace.training, trace.glyphs[1:]):
        state = (slopes[action] * state + offsets[action]) % P
        if not bind(names, coordinates, glyph, state):
            return None
    return Key(coordinates, offsets)


def extensions(fixed, moves):
    unknown = sorted(set(moves) - fixed.keys())
    for values in product(range(P), repeat=len(unknown)):
        yield {**fixed, **dict(zip(unknown, values))}


def exact_local(trace, slopes):
    """Local orbits indexed by offsets, with zero at reset and one at first departure."""
    fixed = {}
    for move, label in zip(trace.training, trace.glyphs[1:]):
        coord = int(label != trace.glyphs[0])
        if move in fixed and fixed[move] != coord:
            return [], 0
        fixed[move] = coord
        if coord:
            break
    tested = 0
    solutions = []
    for offsets in extensions(fixed, trace.training):
        tested += 1
        result = walk(trace, slopes, offsets, 0)
        if result is not None:
            solutions.append(result)
    return solutions, tested


def exact_common(left_solutions, right, slopes):
    """Extend in the left gauge, anchoring the right reset by reversing its prefix."""
    inverses = {move: pow(slope, -1, P) for move, slope in enumerate(slopes)}
    tested = 0
    common = []
    for left in left_solutions:
        anchor_index = next(i for i, g in enumerate(right.glyphs) if g in left.coords)
        anchor_coord = left.coords[right.glyphs[anchor_index]]
        for offsets in extensions(left.offsets, right.training):
            tested += 1
            start = anchor_coord
            for move in reversed(right.training[:anchor_index]):
                start = (start - offsets[move]) * inverses[move] % P
            result = walk(right, slopes, offsets, start, left.coords)
            if result is not None:
                common.append(result)
    return common, tested


def tables(slopes, offsets):
    return {move: tuple((slope * x + offsets[move]) % P for x in range(P))
            for move, slope in enumerate(slopes) if move in offsets}


def explicit_replay(key, trace, slopes, include_train=True):
    by_coord = {value: glyph for glyph, value in key.coords.items()}
    perms = tables(slopes, key.offsets)
    assert all(len(set(perm)) == P for perm in perms.values())
    if include_train:
        state = key.coords[trace.glyphs[0]]
        for move, target in zip(trace.training, trace.glyphs[1:]):
            state = perms[move][state]
            assert by_coord[state] == target
    else:
        state = key.coords[trace.glyphs[-1]]
    out = []
    for move in trace.holdout:
        if move not in perms:
            out.extend([None] * (len(trace.holdout) - len(out)))
            break
        state = perms[move][state]
        out.append(by_coord.get(state))
    return tuple(out)


def rigorous_consensus(keys, trace, slopes):
    options = [set() for _ in trace.holdout]
    for key in keys:
        for bucket, name in zip(options, explicit_replay(key, trace, slopes)):
            bucket.add(name)
    return tuple(min(bucket) if len(bucket) == 1 and None not in bucket else None
                 for bucket in options)


def perm_join(left, right, traces, slopes):
    """Independent audit of candidate pair decisions, using exhaustive scale checks."""
    shared = [glyph for glyph in dict.fromkeys(traces[0].glyphs) if glyph in right.coords]
    first, second = shared[:2]
    anchor_maps = []
    for scale in range(1, P):
        shift = left.coords[first] - scale * right.coords[first]
        coordinate_change = tuple((scale * x + shift) % P for x in range(P))
        if coordinate_change[right.coords[second]] == left.coords[second]:
            anchor_maps.append(coordinate_change)
    assert len(anchor_maps) == 1
    change = anchor_maps[0]
    if any(change[right.coords[glyph]] != left.coords[glyph] for glyph in shared):
        return "shared", None
    merged = dict(left.coords)
    used = {value: glyph for glyph, value in left.coords.items()}
    for glyph, coord in right.coords.items():
        if not bind(used, merged, glyph, change[coord]):
            return "collision", None
    left_moves = tables(slopes, left.offsets)
    right_moves = tables(slopes, right.offsets)
    offsets = dict(left.offsets)
    for move, permutation in right_moves.items():
        transported = tuple(change[permutation[change.index(x)]] for x in range(P))
        if move in left_moves and left_moves[move] != transported:
            return "offset", None
        offsets[move] = transported[0]
    joined = Key(merged, offsets)
    for trace in traces:
        explicit_replay(joined, trace, slopes)
    return "survives", joined


def key_from_json(raw):
    return Key({int(k): v for k, v in raw["coordinates"].items()}, {int(k): v for k, v in raw["offsets"].items()})


def alias(trace, victim, name):
    return Trace(trace.actions, tuple(name if g == victim else g for g in trace.glyphs))


def alias_key(key, victim, name):
    return Key({(name if g == victim else g): value for g, value in key.coords.items()}, key.offsets)


def key_id(key):
    return tuple(sorted(key.coords.items())), tuple(sorted(key.offsets.items()))


def audit_menu(traces, menus, slopes, expected):
    survivors = []
    decisions = []
    for left, right in product(*menus):
        decision, result = perm_join(left, right, traces, slopes)
        decisions.append(decision)
        if result is not None:
            survivors.append(result)
    assert decisions == expected["decisions"]
    assert dict(Counter(decisions[1:])) == expected["wrong_counts"]
    return survivors


def case_audit(case, frozen):
    plant = case["plant"]
    slopes = plant["slopes"]
    traces = tuple(Trace(tuple(w["moves"]), tuple(w["path"][:TRAIN + 1])) for w in plant["windows"])
    targets = [tuple(w["path"][TRAIN + 1:]) for w in plant["windows"]]
    original = Key(dict(zip(plant["chart"], range(P))), dict(enumerate(plant["offsets"])))
    assert len(original.coords) == P
    assert [explicit_replay(original, trace, slopes) for trace in traces] == targets

    menus = [[key_from_json(raw) for raw in menu] for menu in case["menus"]]
    exact = [exact_local(trace, slopes) for trace in traces]
    for trace, menu, (solutions, _) in zip(traces, menus, exact):
        all_ids = {key_id(key) for key in solutions}
        assert len(all_ids) == len(solutions)
        assert len(menu) == min(16, len(solutions))
        for key in menu:
            assert key_id(key) in all_ids
            explicit_replay(key, trace, slopes)
        # Independently recover the planted gauge by ordering the entire field along the anchor step.
        first, second = tuple(dict.fromkeys(trace.glyphs))[:2]
        origin, step = original.coords[first], original.coords[second] - original.coords[first]
        coords = {glyph: next(i for i in range(P) if (origin + i * step) % P == original.coords[glyph])
                  for glyph in trace.support}
        assert menu[0].coords == coords
        for move, source, target in zip(trace.training, trace.glyphs, trace.glyphs[1:]):
            assert menu[0].offsets[move] == (coords[target] - slopes[move] * coords[source]) % P
    sampled = audit_menu(traces, menus, slopes, case["joined"])
    sampled_predictions = [rigorous_consensus(sampled, trace, slopes) for trace in traces]
    assert sampled_predictions == [tuple(w) for w in frozen["predictions"]]
    assert frozen["predictions"] == case["predictions"]

    victim, name = case["decoy"]["alias"]
    decoy_trace = alias(traces[1], victim, name)
    decoy_menus = menus[0], [alias_key(key, victim, name) for key in menus[1]]
    for key in decoy_menus[1]:
        explicit_replay(key, decoy_trace, slopes)
    sampled_decoy = audit_menu((traces[0], decoy_trace), decoy_menus, slopes, case["decoy"])
    decoy_local, decoy_tested = exact_local(decoy_trace, slopes)
    assert {key_id(k) for k in decoy_local} == {key_id(alias_key(k, victim, name)) for k in exact[1][0]}

    exact_join, join_tested = exact_common(exact[0][0], traces[1], slopes)
    exact_decoy, join_decoy_tested = exact_common(exact[0][0], decoy_trace, slopes)
    assert {key_id(k) for k in sampled} <= {key_id(k) for k in exact_join}
    assert {key_id(k) for k in sampled_decoy} <= {key_id(k) for k in exact_decoy}
    complete_predictions = [rigorous_consensus(exact_join, trace, slopes) for trace in traces]
    assert all(y is None or y == target for predicted, truth in zip(complete_predictions, targets)
               for y, target in zip(predicted, truth))
    supported = Key({g: original.coords[g] for trace in traces for g in trace.support},
                    {m: original.offsets[m] for trace in traces for m in trace.training})
    assert [explicit_replay(supported, trace, slopes) for trace in traces] == [
        tuple(w) for w in case["training_chart_ceiling"]
    ]
    return {
        "edition": case["edition"], "case": case["case"],
        "local_tuple_counts": [n for _, n in exact],
        "exact_local_counts": [len(keys) for keys, _ in exact],
        "join_tuple_count": join_tested,
        "decoy_tuple_counts": [decoy_tested, join_decoy_tested],
        "exact_join_count": len(exact_join), "exact_decoy_count": len(exact_decoy),
        "sampled_models_replayed": sum(map(len, menus)),
        "sampled_pair_decisions_audited": len(case["joined"]["decisions"]) + len(case["decoy"]["decisions"]),
        "complete_predictions": complete_predictions,
        "predictions_unchanged": complete_predictions == sampled_predictions,
    }


def main():
    signal.alarm(300)
    started = perf_counter()
    data = json.loads(BASELINE.read_text())
    sealed = SEAL.read_bytes()
    assert sha256(sealed).hexdigest() == data["prediction_sha256"]
    results = [case_audit(case, frozen) for case, frozen in zip(data["cases"], json.loads(sealed))]
    assert len(results) == len(data["cases"]) == len(json.loads(sealed))
    exact_menus = [row["exact_local_counts"][0] * row["exact_local_counts"][1] for row in results]
    summary = {
        "planted_transitions_replayed": 64 * len(results),
        "sampled_local_models_replayed": sum(row["sampled_models_replayed"] for row in results),
        "sampled_pair_decisions_audited": sum(row["sampled_pair_decisions_audited"] for row in results),
        "exact_wrong_total": sum(count - 1 for count in exact_menus),
        "exact_wrong_pruned": sum(count - row["exact_join_count"] for row, count in zip(results, exact_menus)),
        "exact_decoy_survivors": sum(row["exact_decoy_count"] for row in results),
        "same_predictions": sum(row["predictions_unchanged"] for row in results),
    }
    receipt = {"script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
               "baseline_sha256": sha256(BASELINE.read_bytes()).hexdigest(), "runtime_seconds": perf_counter() - started,
               "summary": summary, "cases": results}
    (RESULTS / "exact_replay.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
