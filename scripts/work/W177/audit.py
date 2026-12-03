"""Independently replay decisions, score placements, and pose overhang challenges."""

import argparse
import random
from collections import Counter, defaultdict
from itertools import combinations, product

import boundary_screen as sc
from scripts.work.W154.replay import coordinate_graph, graph_summary, within
from scripts.work.W103.replay import reencode, wire_by_source_slot

CHALLENGES = sc.WORK / "challenges.json"
GRADE = sc.WORK / "challenge_grade.json"
ENDPOINTS = sc.RESULTS / "endpoints.json"
EVALUATION = sc.RESULTS / "evaluation.json"


def literal_source(rows, periods, chart, bank=None):
    chart = tuple(map(tuple, chart))
    assert len(chart) == len(set(chart)) == 83 and set(chart) <= set(sc.CUBE)
    source = []
    for row, period in zip(rows, periods):
        wire = wire_by_source_slot(row, period)
        obtained = [tuple(chart[label][axis] for label, axis in (wire[pos, a] for a in range(3)))
                    for pos in range(sc.SIZE)]
        assert reencode(obtained, period, chart) == tuple(row)
        source.append(obtained)
    support = set().union(*map(set, source))
    assert len(support) <= 27
    if bank is not None:
        assert len(bank) == len(set(bank)) == 27 and support <= set(bank) <= set(sc.CUBE)
    return source


def mismatch_counts(source, windows):
    counts = []
    for row, window in enumerate(windows, 1):
        if window is None:
            counts.append(None)
            continue
        a, b, width = window
        counts.append(sum(x != y for x, y in zip(source[0][a:a + width], source[row][b:b + width])))
    return counts


def symbolic_row(row, period, window=None):
    words = [tuple((row, i, axis) for axis in range(3)) for i in range(sc.SIZE)]
    if window is not None:
        a, b, width = window
        words[b:b + width] = [tuple((0, i, axis) for axis in range(3)) for i in range(a, a + width)]
    answer = []
    for i in range(0, len(words), period):
        block = words[i:i + period]
        lanes = [cell[axis] for axis in range(3) for cell in block]
        answer.extend(tuple(lanes[j:j + 3]) for j in range(0, len(lanes), 3))
    return answer


def independent_index():
    geometry = sorted((a, b, width) for width in range(12, 24)
                      for a, b in product(range(min(12, 27 - width)), repeat=2))
    assert geometry == list(sc.GEOMETRIES)
    main = sc.compile_index()
    result = ({}, {})
    for receiver in (1, 2):
        expected = result[receiver - 1]
        for setting, periods in enumerate(sc.PERIODS):
            anchor = {word: i for i, word in enumerate(symbolic_row(0, periods[0]))}
            assert len(anchor) == 26
            for window in geometry:
                receiving = symbolic_row(receiver, periods[receiver], window)
                expected[setting, window] = tuple(sorted((anchor[word], i)
                                                          for i, word in enumerate(receiving) if word in anchor))
        assert list(expected.items()) == [((t, w), forced) for t, w, forced in main[receiver - 1]]
    return result


def direct_mask(mode):
    if mode == "original":
        return set(range(27))
    fixed = (0, 8, 18, 26) if mode == "hinted" else (0, 11, 21, 26)
    return {i for point in fixed for i in range(max(0, point - 2), min(27, point + 3))}


def mask_contains(window, mode):
    a, b, width = window
    return {a, b, a + width, b + width} <= direct_mask(mode)


def replay_choices(rows, sealed, index):
    replayed = []
    for receiver, plans in enumerate(index, 1):
        observations = {(i, j) for i, j in product(range(26), repeat=2)
                        if rows[0][i] == rows[receiver][j]}
        eligible = []
        for (setting, window), forced in plans.items():
            if len(forced) >= 2 and observations.issuperset(forced):
                distinct = len({rows[receiver][j] for _, j in forced})
                if distinct >= 2:
                    eligible.append([distinct, len(forced), list(window), setting])
        assert eligible == sealed["options"][receiver - 1]
        replayed.append(eligible)
    for mode, record in sealed["modes"].items():
        choices = []
        for leg in replayed:
            ordered = sorted((x for x in leg if mask_contains(x[2], mode)),
                             key=lambda e: (-e[0], -e[1], e[2][2], e[2], e[3]))
            choices.append(ordered[0] if ordered else None)
        assert choices == record["choices"]


def verify_draws(draws, groups):
    geometry = tuple(w for w in sc.GEOMETRIES if w[2] <= 18 and mask_contains(w, "hinted"))
    assert geometry == sc.plant_menu()
    assert len(groups) == sum(record["kept"] for record in draws)
    counts = []
    for setting, record in enumerate(draws):
        retained = 0
        for num in range(record["attempts"]):
            seed = sc.SEED_BASE + setting * sc.DRAW_CAP + num
            geom = random.Random(seed + 500000)
            tracts = [geometry[geom.randrange(len(geometry))] for _ in range(2)]
            absent = 2 - retained % 2
            rng = random.Random(seed)
            bank = rng.sample(sc.CUBE, 27)
            base = [[bank[rng.randrange(27)] for _ in range(26)] for _ in range(3)]
            a, _, width = tracts[absent - 1]
            copied = base[0][a:a + width]
            equal_count = sum(x == y for x, y in combinations(copied, 2))
            null_rng = random.Random(seed + 100000)
            for num_null in range(1, 65):
                null = [bank[null_rng.randrange(27)] for _ in copied]
                if null != copied and sum(x == y for x, y in combinations(null, 2)) == equal_count:
                    break
            else:
                assert seed not in groups
                continue
            assert seed in groups and set(groups[seed]) == set(sc.ARMS)
            retained += 1
            order = random.Random(seed + 400000).sample(bank, len(bank))
            remap = dict(zip(order, order[1:] + order[:1]))
            for arm, truth in groups[seed].items():
                assert truth["tuple_index"] == setting and truth["tracts"] == list(map(list, tracts))
                assert truth["bank"] == list(map(list, bank))
                assert truth["match"] == {"pairs": equal_count, "draws": num_null}
                assert truth["absent"] == (None if arm == "two" else absent)
                expected = [cells.copy() for cells in base]
                for receiver, (a, b, width) in enumerate(tracts, 1):
                    anchor = base[0][a:a + width]
                    replacement = anchor
                    if receiver == absent and arm == "one":
                        replacement = null
                    elif receiver == absent and arm == "renamed":
                        replacement = [remap[cell] for cell in anchor]
                        assert all(x != y for x, y in zip(anchor, replacement))
                    expected[receiver][b:b + width] = replacement
                assert truth["source"] == [[list(cell) for cell in row] for row in expected]
            if retained == sc.N_PER_TUPLE:
                assert num + 1 == record["attempts"]
        assert retained == record["kept"]
        assert record["attempts"] <= sc.DRAW_CAP
        assert record["attempts"] - retained == record["failed_match"]
        counts.append(retained)
    return counts


def replay_closure(rows, choices, chart, expected):
    windows = [choice[2] if choice else None for choice in choices]
    survivor_sets = {"row1": [], "row2": [], "union": []}
    true_mismatches = []
    for i, periods in enumerate(sc.PERIODS):
        edge_sets, mismatches = coordinate_graph(rows, periods, windows, chart)
        true_mismatches.append(mismatches)
        for key, edges, recorded in zip(survivor_sets, (edge_sets[:1], edge_sets[1:], edge_sets), expected[i]):
            replay = graph_summary(edges)
            assert replay == recorded
            if not replay["rejected"]:
                survivor_sets[key].append(i)
    return survivor_sets, true_mismatches


def summarize_mode(tally, arm, record, truth, survivor_sets, mismatch):
    true_idx = truth["tuple_index"]
    windows = [choice[2] if choice else None for choice in record["choices"]]
    genuine = [truth["absent"] != r for r in (1, 2)]
    shifts = [bool(real and window and window[1] - window[0] == tract[1] - tract[0])
              for real, window, tract in zip(genuine, windows, truth["tracts"])]
    contained = [bool(real and within(window, tract)) for real, window, tract in
                 zip(genuine, windows, truth["tracts"])]
    exact = [bool(real and window == tract) for real, window, tract in
             zip(genuine, windows, truth["tracts"])]
    assert not any(correct and unequal for correct, unequal in zip(contained, mismatch))
    survivors = survivor_sets["union"]
    unique = survivors == [true_idx]
    dual = all(windows)
    overhang = [shift and not correct and bool(differences)
                for shift, correct, differences in zip(shifts, contained, mismatch)]
    tally.update({"packets": 1, "dual": dual, "false_dual": arm != "two" and dual,
                  "false_dual_closure_survives": arm != "two" and dual and bool(survivors),
                  "wrong_unique": len(survivors) == 1 and not unique,
                  "correct_shift_legs": sum(shifts), "contained_legs": sum(contained),
                  "exact_legs": sum(exact), "overhang_legs": sum(overhang),
                  "dual_correct_shift": all(shifts), "dual_contained": all(contained),
                  "dual_exact": all(exact), "unique_true": unique,
                  "correct_dual_unique_true": all(contained) and unique,
                  "exact_dual_unique_true": all(exact) and unique,
                  "dual_contains_literal_overhang_closure_survives": dual and any(overhang) and true_idx in survivors,
                  "true_rejected_at_correct_dual": all(contained) and true_idx not in survivors})
    return {"selected": windows, "survivors": survivor_sets, "mismatches": mismatch,
            "contained": contained, "shifts": shifts, "exact": exact}


def alternative_windows(tracts):
    selected = []
    full_menu = set(sc.GEOMETRIES)
    for leg, (a, b, width) in enumerate(tracts):
        for left, right in product(range(4), repeat=2):
            window = (a - left, b - left, width + left + right)
            if left + right and window in full_menu and not mask_contains(window, "hinted"):
                selected.append((left + right, leg, window))
    return sorted(selected)


def endpoint_ranges(windows):
    a, b, width = zip(*windows) if windows else ([], [], [])
    columns = (a, [i + n for i, n in zip(a, width)], b, [j + n for j, n in zip(b, width)])
    return [[min(values), max(values)] if values else None for values in columns]


def endpoint_choices(rows, source, truth, options):
    plans = []
    periods = sc.PERIODS[truth["tuple_index"]]
    chart = [tuple(cell) for cell in truth["chart"]]
    tracts = truth["tracts"]
    closures = []
    for leg, (a, b, _) in enumerate(tracts):
        observed = {(tuple(item[2]), item[3]) for item in options[leg]}
        windows = [w for w in sc.GEOMETRIES if w[1] - w[0] == b - a]
        surviving = set()
        for window in windows:
            test = list(tracts)
            test[leg] = window
            primary = sc.prior.prior.stages(rows, periods, test, 0)["combined"]
            primary["colliding_labels"] = [list(pair) for pair in primary["colliding_labels"]]
            edges, _ = coordinate_graph(rows, periods, test, chart)
            independent = graph_summary(edges)
            assert primary == independent
            if not independent["rejected"]:
                surviving.add(window)
        closures.append(surviving)
        leg_result = {"tested": len(windows), "candidate_sets": {}}
        assert tuple(tracts[leg]) in surviving
        for mode in sc.MODES:
            allowed = sorted(w for w in surviving if mask_contains(w, mode))
            aliased = [w for w in allowed if (w, truth["tuple_index"]) in observed]
            leg_result["candidate_sets"][mode] = {"windows": allowed, "ranges": endpoint_ranges(allowed),
                                                  "aliased": aliased, "alias_ranges": endpoint_ranges(aliased)}
        plans.append(leg_result)
    options_n = 0
    collisions = 0
    literal_extensions = 0
    challenge = None
    alternatives = alternative_windows(tracts)
    for extension, leg, window in alternatives:
        options_n += 1
        windows = list(tracts)
        windows[leg] = window
        mismatches = mismatch_counts(source, windows)
        if not mismatches[leg]:
            literal_extensions += 1
        elif window not in closures[leg]:
            collisions += 1
        else:
            assert not mismatches[1 - leg]
            aliased = any(item[2] == list(window) and item[3] == truth["tuple_index"] for item in options[leg])
            challenge = {"id": truth["id"], "rows": rows, "periods": periods, "windows": windows}
            grading = {"id": truth["id"], "leg": leg, "extension": extension, "alias_eligible": aliased,
                       "plant_mismatch_counts": mismatches, "true_windows": tracts}
            break
    else:
        grading = None
    return {"id": truth["id"], "tracts": tracts, "tuple_index": truth["tuple_index"],
            "legs": plans, "alternatives": len(alternatives), "examined_in_order": options_n,
            "literal_extensions_before_challenge": literal_extensions,
            "collision_before_challenge": collisions}, challenge, grading


def evaluate():
    public, truths, sealed = map(sc.read, (sc.PUBLIC, sc.TRUTH, sc.SEALED))
    assert sealed["public"] == sc.digest(sc.PUBLIC)
    assert truths["protocol"] == sealed["protocol"] == sc.protocol_pin()
    truth_packets = truths["packets"]
    assert len(public) == len(truth_packets) == len(sealed["packets"])
    grouped = defaultdict(dict)
    for item in truth_packets:
        assert item["arm"] not in grouped[item["seed"]]
        grouped[item["seed"]][item["arm"]] = item
    verified = verify_draws(truths["counts"], grouped)
    index = independent_index()
    boards = {mode: {arm: Counter() for arm in sc.ARMS} for mode in sc.MODES}
    by_tuple = [{mode: Counter() for mode in sc.MODES} for _ in sc.PERIODS]
    endpoint_audits, challenges, grading, records = [], [], [], []
    oracle = {mode: Counter() for mode in sc.MODES}
    for cipher, truth, selected in zip(public, truth_packets, sealed["packets"]):
        assert cipher["id"] == truth["id"] == selected["id"]
        rows = cipher["rows"]
        arm = truth["arm"]
        setting = truth["tuple_index"]
        chart = [tuple(cell) for cell in truth["chart"]]
        source = literal_source(rows, sc.PERIODS[setting], chart, list(map(tuple, truth["bank"])))
        assert source == [list(map(tuple, row)) for row in truth["source"]]
        replay_choices(rows, selected, index)
        outputs = {}
        for mode, record in selected["modes"].items():
            sets, mismatches = replay_closure(rows, record["choices"], chart, record["closure"])
            tally = Counter()
            outputs[mode] = summarize_mode(tally, arm, record, truth, sets, mismatches[setting])
            boards[mode][arm].update(tally)
            if arm == "two":
                by_tuple[setting][mode].update(tally)
                available = [any(within(w, t) and mask_contains(w, mode) for _, _, w, _ in leg)
                             for leg, t in zip(selected["options"], truth["tracts"])]
                true_period_available = [any(within(w, t) and mask_contains(w, mode) and p == setting
                                             for _, _, w, p in leg)
                                         for leg, t in zip(selected["options"], truth["tracts"])]
                oracle[mode].update({"legs": sum(available), "dual": all(available),
                                     "true_tuple_legs": sum(true_period_available),
                                     "true_tuple_dual": all(true_period_available)})
        records.append({"id": truth["id"], "seed": truth["seed"], "arm": arm, "tuple_index": setting,
                        "tracts": truth["tracts"], "absent": truth["absent"], "by_mode": outputs})
        if arm == "two":
            entry, challenge, metadata = endpoint_choices(rows, source, truth, selected["options"])
            endpoint_audits.append(entry)
            if challenge:
                challenges.append(challenge)
                grading.append(metadata)
    pins = {"protocol": sc.protocol_pin(), "public": sc.digest(sc.PUBLIC),
            "synthetic_truth": sc.digest(sc.TRUTH), "sealed": sc.digest(sc.SEALED)}
    sc.write(CHALLENGES, challenges)
    sc.write(GRADE, {"challenges": sc.digest(CHALLENGES), "grading": grading})
    sc.write(ENDPOINTS, {"pins": pins, "receivers": endpoint_audits})
    summary = {"draws": truths["counts"], "seed_replays": sum(verified), "boards": boards,
               "by_tuple": by_tuple, "contained_candidate_oracle": oracle,
               "endpoint_closure_checks": sum(leg["tested"] for item in endpoint_audits for leg in item["legs"]),
               "independently_replayed_closure_stages": len(public) * len(sc.MODES) * len(sc.PERIODS) * 3,
               "chart_cells_reencoded": len(public) * 78, "alternate_challenges": len(challenges),
               "challenge_alias_eligible": sum(item["alias_eligible"] for item in grading)}
    sc.write(EVALUATION, {"pins": pins, **summary, "packets": records})
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    sc.run_stage("evaluate", evaluate)
