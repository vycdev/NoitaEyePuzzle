"""Attribute third-copy gains to chart bindings and test chart-specific controls."""

import random
import time
from collections import Counter, defaultdict
from itertools import combinations

from design import ARMS, BOUNDARY, OBSERVED, RESULTS, TYPES, WORK, load, no_doubles, record, save, tagged, utc
from runpy import run_path
from pathlib import Path

LITERAL = run_path(str(Path(__file__).resolve().parents[1] / "W137/replay.py"))["literal_encrypt"]


def partial(pairs):
    pairs = set(pairs)
    forward = dict(pairs)
    reverse = {value: key for key, value in pairs}
    assert len(pairs) == len(forward) == len(reverse)
    return forward, reverse


def contradicts(mapping, arrow):
    left, right = mapping
    symbol, label = arrow
    return left.get(symbol, label) != label or right.get(label, symbol) != symbol


def conflicts(mapping, arrows):
    return {i for i, arrow in enumerate(arrows) if contradicts(mapping, arrow)}


def min_certificate(footprints):
    alternatives = list(map(frozenset, footprints))
    signatures = {}
    for column in sorted(set().union(*alternatives)):
        signature = sum(1 << i for i, choices in enumerate(alternatives) if column in choices)
        signatures.setdefault(signature, column)
    full = (1 << len(alternatives)) - 1
    ids = list(signatures)
    attempts = 0
    for n in range(1, len(ids) + 1):
        for selected in combinations(ids, n):
            attempts += 1
            union = 0
            for entry in selected:
                union |= entry
            if union == full:
                return [signatures[entry] for entry in selected], attempts
            if attempts == 100_000:
                return None, attempts
    raise AssertionError("all rivals had a conflict and all observations were available")


def nearest_chart(required, planted):
    """Keep every planted binding not contradicted or displaced by a requirement."""
    alternate = dict(required)
    used = set(required.values())
    alternate.update({key: value for key, value in planted.items() if key not in required and value not in used})
    unused = sorted(set(planted.values()) - set(alternate.values()))
    alternate.update(zip(sorted(set(planted) - set(alternate)), unused))
    assert len(alternate) == len(set(alternate.values())) == len(planted)
    moves = {key for key, glyph in alternate.items() if glyph != planted[key]}
    forced = {key for key, glyph in required.items() if glyph != planted[key]}
    displaced = {key for key in planted if planted[key] in {required[k] for k in forced}}
    assert forced | displaced == moves
    return alternate, moves


def classify(survivors):
    types = {row[0] for row in survivors}
    return next(iter(types)) if len(types) == 1 else None


def survives_by_partition(pairs):
    distinct = set(pairs)
    return len(distinct) == len({x for x, _ in distinct}) == len({y for _, y in distinct})


def evidence(packet, answer, grade, survivors, chart):
    intact = packet["intact"]
    _, glyph_b, glyph_c = packet["observed"]
    c_kinds = tagged(intact)
    arrows = list(zip(c_kinds, glyph_c))
    c_novel = []
    seen = set(arrows[:BOUNDARY])
    for i, arrow in enumerate(arrows[BOUNDARY:], BOUNDARY):
        if arrow not in seen:
            c_novel.append((i, arrow))
            seen.add(arrow)
    unique_arrows = [arrow for _, arrow in c_novel]
    footprints = [conflicts(by, unique_arrows) for _, _, by, _ in survivors]
    if answer["arm"] not in TYPES:
        return c_novel, None
    unwanted = [i for i, row in enumerate(survivors) if row[0] != answer["arm"]]
    if not unwanted:
        return c_novel, None
    if all(footprints[i] for i in unwanted):
        earliest = max(min(c_novel[j][0] for j in footprints[i]) for i in unwanted) - BOUNDARY + 1
        indices, tried = min_certificate([footprints[i] for i in unwanted])
        bindings = None
        if indices is not None:
            bindings = [c_novel[j] for j in indices]
            assert all(not survives_by_partition(survivors[i][3] + [edge for _, edge in bindings])
                       for i in unwanted)
        assert grade["calls"]["C24"] == answer["arm"]
        return c_novel, {"resolved_at_flank_width": earliest, "rival_count": len(unwanted),
                         "minimal_bindings": bindings, "subset_tests": tried}
    retained = [survivors[i] for i in unwanted if not footprints[i]]
    ranked = []
    for kind, variant, mapping, pairs in retained:
        required, _ = partial(pairs + arrows)
        alternate, moved = nearest_chart(required, chart)
        assert LITERAL(variant, alternate)[:len(glyph_b)] == glyph_b
        assert LITERAL(intact, alternate) == glyph_c
        ranked.append((len(moved), kind, variant,
                       [[*key, chart[key], alternate[key]] for key in sorted(moved)]))
    assert grade["calls"]["C24"] is None
    changes, kind, variant, moved = min(ranked)
    return c_novel, {"rival_count": len(unwanted), "remaining_rivals": len(retained),
                     "rival_type": kind, "variant": variant, "minimum_moved_slots": changes,
                     "moved_bindings": moved}


def rechart(answer, intact, chart, pinned, rng):
    movable = [key for key in sorted(chart) if key not in pinned]
    relabelled = [chart[key] for key in movable]
    rng.shuffle(relabelled)
    replacement = chart | dict(zip(movable, relabelled))
    normal = LITERAL(intact, chart)
    counterfactual = LITERAL(intact, replacement)
    assert len(set(zip(normal, counterfactual))) == len(set(normal)) == len(set(counterfactual))
    front, tail = answer["carriers"][2]
    tail = tail.copy()
    carrier_replacement = False
    if counterfactual[-1] == tail[0]:
        banned = {counterfactual[-1], tail[1], answer["carriers"][0][1][0]}
        tail[0] = rng.choice([glyph for glyph in chart.values() if glyph not in banned])
        carrier_replacement = True
    assert no_doubles(front + counterfactual + tail)
    return counterfactual, carrier_replacement


def main():
    utc_begin, clock = utc(), time.perf_counter()
    seal = load(RESULTS / "seal.json")
    assert seal["predictions"] == record(WORK / "calls.json")
    assert seal["packets"] == record(WORK / "packets.json")
    assert load(RESULTS / "inputs.json")["edit_manifest"] == record(WORK / "edits.json")
    grade = load(RESULTS / "grades.json")
    packets, truth, calls = (load(WORK / f"{name}.json") for name in ("packets", "edits", "calls"))
    groups = defaultdict(list)
    evidence_rows = {}
    rng = random.Random(1610401)
    for ident, packet in packets.items():
        answer = truth[ident]
        source = answer["source"]
        key = answer["language"], source["rune"], source["offset"]
        _, b, _ = packet["observed"]
        cached = []
        for kind, variant in calls[ident]["calls"]["AB"]["survivors"]:
            pairs = list(zip(tagged(variant), b))
            cached.append((kind, variant, partial(pairs), pairs))
        shared = {(letter, phase): glyph for letter, phase, glyph in answer["charts"][1]}
        novel, evidence_row = evidence(packet, answer, grade["cases"][ident], cached, shared)
        if evidence_row is not None:
            evidence_rows[ident] = evidence_row | {"arm": answer["arm"]}
        groups[key].append((ident, packet, answer, shared, cached, novel))

    tally = defaultdict(Counter)
    shuffles = Counter()
    for rows in groups.values():
        _, sample, answer, chart, _, novel = rows[0]
        intact = sample["intact"]
        clean_kinds = tagged(intact)
        for tag, cutoff in (("fix_core", BOUNDARY), ("fix_16", BOUNDARY + OBSERVED)):
            pinned = set(clean_kinds[:cutoff])
            for _ in range(32):
                drift, altered_carrier = rechart(answer, intact, chart, pinned, rng)
                assert drift[:cutoff] == sample["observed"][2][:cutoff]
                changed = drift != sample["observed"][2]
                changed_bindings = [(symbol, drift[i]) for i, (symbol, _) in novel]
                reference_pairs = list(zip(clean_kinds, drift))
                assert survives_by_partition(reference_pairs)
                shuffles[tag, "draws"] += 1
                shuffles[tag, "changed"] += changed
                shuffles[tag, "altered_carriers"] += altered_carrier
                for ident, _, planting, _, candidates, _ in rows:
                    accepted = [(kind, variant) for kind, variant, mapping, _ in candidates
                                if not conflicts(mapping, changed_bindings)]
                    direct = [(kind, variant) for kind, variant, _, pairs in candidates
                              if survives_by_partition(pairs + reference_pairs)]
                    assert accepted == direct
                    if not changed:
                        assert len(accepted) == sum(grade["cases"][ident]["counts"]["C24"].values())
                    kind = planting["arm"]
                    label = classify(accepted)
                    wrong = label is not None and label != kind
                    planted = next((variant for candidate_kind, variant, _, _ in candidates
                                    if candidate_kind == kind and
                                    LITERAL(variant, chart) == planting["bodies"][1][
                                        len(planting["carriers"][1][0]):-len(planting["carriers"][1][1])]),
                                   None)
                    assert planted is not None
                    correct_independent = classify([(k, v) for k, v, _, _ in candidates])
                    assert correct_independent == grade["cases"][ident]["calls"]["AB"]
                    row = tally[tag, kind]
                    row["draws"] += 1
                    row["changed"] += changed
                    row["empty_changed"] += changed and not accepted
                    row["lost_plant_changed"] += changed and (kind, planted) not in accepted
                    row["correct_changed"] += changed and label == kind
                    row["wrong_singleton_changed"] += changed and wrong
                    row["false_one_edit_changed"] += changed and wrong and label in TYPES
                    row["AB_candidate_checks"] += len(candidates)
    out = {
        "mechanism": evidence_rows, "draws": {" ".join(pair): n for pair, n in shuffles.items()},
        "control": {tag: {kind: tally[tag, kind] for kind in ARMS} for tag in ("fix_core", "fix_16")},
        "start_utc": utc_begin, "end_utc": utc(), "seconds": time.perf_counter() - clock,
    }
    save(RESULTS / "chart_controls.json", out)
    print({"draws": out["draws"], "tallies": out["control"], "seconds": out["seconds"]})


if __name__ == "__main__":
    main()
