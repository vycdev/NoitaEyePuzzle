"""Independently replay synthetic construction, sealed profiles and decisions."""

import argparse
import itertools
from collections import Counter
from time import perf_counter

import common as c


W049 = c.prior.w049()


def packed_profiles(bodies, phase, chart):
    """Base-four digits count classes without carry in a three-cell window."""
    codes = [4 ** cls for cls in chart]
    result = []
    for body in bodies:
        out = []
        for p in range(phase, len(body) - 2, 3):
            value = codes[body[p]] + codes[body[p + 1]] + codes[body[p + 2]]
            out.append([p, value & 3, (value >> 2) & 3, value >> 4])
        result.append(out)
    return result


def measure_links(profiles):
    invalid, broken, links = 0, 0, 0
    for body in profiles:
        previous = None
        for _, *counts in body:
            if 3 in counts:
                invalid += 1
            elif 2 in counts:
                if previous is not None:
                    links += 1
                    broken += counts[previous] != 2
                previous = counts.index(0)
    return invalid, broken, links


def independent_score(bodies, phase, chart, profiles):
    result = measure_links(profiles)
    classes = [[chart[label] for label in body] for body in bodies]
    check = W049.score_split(classes, phase)
    assert result == (check["class_violations"], check["recurrence_violations"], check["link_count"])
    return dict(zip(("illegal", "broken", "links"), result))


def accepts(score):
    return score["illegal"] == score["broken"] == 0 and score["links"] >= c.MIN_LINKS


def common_prefix(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


def doubled_mask(body, chart, phase):
    roles = []
    for p in range(phase, len(body) - 2, 3):
        classes = [chart[x] for x in body[p:p + 3]]
        if len(set(classes)) == 3:
            roles.append(())
        else:
            roles.append(tuple(i for i, cls in enumerate(classes) if classes.count(cls) > 1))
    return roles


def check_construction(training, arms, truth):
    chart, phase = truth["chart"], truth["phase"]
    canonical = c.prior.canonical(chart)
    labels = [x for group in truth["ranks"] for x in group]
    assert sorted(labels) == list(range(sum(c.SIZES)))
    assert tuple(chart.count(cls) for cls in range(3)) == c.SIZES
    assert all(chart[x] == cls for cls, group in enumerate(truth["ranks"]) for x in group)
    plant = training + arms["plant"]
    assert [[chart[x] for x in body] for body in plant] == truth["plant_classes"]
    groups = {body: i for i, group in enumerate(c.GROUPS) for body in group}
    longest = {frozenset((first, held)) for first, _, held in c.GROUPS}
    for test in arms.values():
        bodies = training + test
        assert tuple(map(len, bodies)) == c.LENGTHS
        for i, body in enumerate(bodies):
            assert Counter(body) == Counter(plant[i])
            assert all(x != y for x, y in zip(body, body[1:]))
            assert body[:phase + 19] == plant[i][:phase + 19]
        for i, j in itertools.combinations(range(len(bodies)), 2):
            expected = 6 if groups[i] != groups[j] else 18 if frozenset((i, j)) in longest else 12
            assert common_prefix(bodies[i], bodies[j]) == phase + expected

    plant_rows = packed_profiles(plant, phase, chart)

    def state(rows, end):
        imperfect = [row[1:] for row in rows if row[0] + 3 <= end and 2 in row[1:]]
        return imperfect[-1].index(0) if imperfect else None

    for i, rows in enumerate(plant_rows):
        assert state(rows, phase + 6) == truth["states"]["root"]
        g = groups[i]
        assert state(rows, phase + 12) == truth["states"]["medium"][g]
        if i != c.GROUPS[g][1]:
            assert state(rows, phase + 18) == truth["states"]["long"][g]
    assert measure_links(plant_rows)[:2] == (0, 0)

    expected = [body.copy() for body in arms["plant"]]
    b, i, j = truth["swap"]["edit"]
    assert phase + 19 <= i < j
    expected[b][i], expected[b][j] = expected[b][j], expected[b][i]
    assert expected == arms["swap"] and expected != arms["plant"]
    assert [doubled_mask(body, chart, phase) for body in arms["plant"]] == [
        doubled_mask(body, chart, phase) for body in arms["swap"]]
    protect = phase + 19
    for plant_body, rot, start, offset, menu_size in zip(
        arms["plant"], arms["rotation"], truth["rotation"]["starts"], truth["rotation"]["offsets"],
        truth["rotation"]["eligible_per_body"],
    ):
        def offsets_at(cut):
            # Rotation creates only the original end/start seam and the new prefix seam.
            if plant_body[-1] == plant_body[cut]:
                return []
            return [d for d in range(1, len(plant_body) - cut)
                    if d % 3 and plant_body[cut - 1] != plant_body[cut + d]
                    and plant_body[cut + d:] + plant_body[cut:cut + d] != plant_body[cut:]]

        assert protect <= start < len(plant_body) - 1
        assert all(not offsets_at(cut) for cut in range(protect, start))
        legal_offsets = offsets_at(start)
        assert offset in legal_offsets and menu_size == len(legal_offsets)
        assert rot[:start] == plant_body[:start]
        assert rot[start:] == plant_body[start + offset:] + plant_body[start:start + offset]

    scores = {}
    for arm, bodies in arms.items():
        profiles = packed_profiles(bodies, phase, canonical)
        assert profiles == truth["profiles"][arm]
        scores[arm] = independent_score(bodies, phase, canonical, profiles)
    assert accepts(scores["plant"])
    assert scores["swap"]["illegal"] == 0
    assert scores["swap"]["links"] == scores["plant"]["links"]
    assert scores["swap"]["broken"] == truth["swap"]["broken_links"] > 0
    return scores


def matching_cells(predicted, truth):
    return sum(len(set(map(tuple, guessed)) & set(map(tuple, actual)))
               for guessed, actual in zip(predicted, truth))


def replay_selection(training, selected):
    """Cross-check witness legality and reconstruct earliest-phase selection."""
    import ambiguity

    choices = []
    for phase in selected["phases"]:
        p = phase["phase"]
        for text in phase["legal"]:
            chart = tuple(map(int, text))
            assert tuple(chart.count(cls) for cls in range(3)) == c.SIZES
            assert chart == c.prior.canonical(chart)
            windows = ambiguity.triplet_labels(training, p)
            assert ambiguity.prefix_identity(windows, chart)
            profiles = packed_profiles(training, p, chart)
            score = independent_score(training, p, chart, profiles)
            assert score["illegal"] == score["broken"] == 0
            choices.append((p, text))
    if choices:
        phase, text = min(choices)
        assert selected["selected"] == {"phase": phase, "chart": text}
    else:
        assert selected["selected"] is None
    assert len(choices) == len(set(choices))
    return choices


def unanimous(profiles, bodies):
    if not profiles:
        return [[] for _ in bodies]
    result = []
    for stack in zip(*profiles):
        maps = [{row[0]: row[1:] for row in rows} for rows in stack]
        result.append([row for row in stack[0] if all(m.get(row[0]) == row[1:] for m in maps[1:])])
    return result


def grade(cohort):
    import ambiguity

    started, wall = c.utc(), perf_counter()
    prediction_path = c.receipt(cohort, "predictions")
    c.verify(prediction_path, c.load(c.receipt(cohort, "prediction_seal"))["predictions"])
    predictions = c.load(prediction_path)
    selection_path = c.receipt(cohort, "selection")
    c.verify(selection_path, predictions["selection"])
    c.verify(selection_path, c.load(c.receipt(cohort, "selection_seal"))["selection"])
    selection = c.load(selection_path)
    metadata = c.load(c.receipt(cohort, "inputs"))["files"]
    assert selection["training"] == metadata["training"] and predictions["holdout"] == metadata["holdout"]
    raw = {}
    for name in ("training", "holdout", "answers"):
        path = c.datafile(cohort, name)
        c.verify(path, metadata[name])
        raw[name] = c.load(path)
    counts, records, witnesses_count = Counter(), {}, Counter()
    tiny_radius = ambiguity.tiny()
    for key, chosen in selection["packets"].items():
        training, arms, truth = (raw[name][key] for name in ("training", "holdout", "answers"))
        realized = check_construction(training, arms, truth)
        true_phase, true_chart = truth["phase"], c.prior.canonical(truth["chart"])
        row = {"true_phase": true_phase, "true_chart": true_chart, "true_chart_scores": realized,
               "swap_edit": truth["swap"], "rotation": truth["rotation"], "status": chosen["status"]}
        records[key] = row
        for arm in c.ARMS:
            counts[f"{arm}_true_profiles"] += sum(map(len, truth["profiles"][arm]))
        if chosen["status"] == "unknown":
            counts["unknown"] += 1
            continue
        choices = replay_selection(training, chosen)
        row["training_witnesses"] = len(choices)
        witnesses_count[len(choices)] += 1
        row["arms"] = {}
        planted_pick = (true_phase, "".join(map(str, true_chart)))
        counts["true_chart_in_menu"] += planted_pick in choices
        counts["true_chart_in_baseline"] += planted_pick[1] in chosen["phases"][true_phase]["legal_baseline"]
        counts["any_chart"] += bool(choices)
        for arm, bodies in arms.items():
            answers = truth["profiles"][arm]
            expected = predictions["packets"][key][arm]
            profiles = [packed_profiles(bodies, p, list(map(int, text))) for p, text in choices]
            consensus = unanimous(profiles, bodies)
            assert consensus == expected["agreement_profiles"]
            counts[f"{arm}_unanimous"] += sum(map(len, consensus))
            counts[f"{arm}_unanimous_correct"] += matching_cells(consensus, answers)
            result = {"pass": False, "unanimous_starts": [[row[0] for row in body] for body in consensus]}
            if choices:
                p, text = min(choices)
                forecast = profiles[choices.index((p, text))]
                assert forecast == expected["selected_profiles"]
                score = independent_score(bodies, p, tuple(map(int, text)), forecast)
                exact = p == true_phase and forecast == answers
                passed = accepts(score) and (arm != "plant" or exact)
                result.update(phase=p, **score, exact=exact, **{"pass": passed},
                              exact_profile_count=matching_cells(forecast, answers),
                              predicted_profile_count=sum(map(len, forecast)))
                counts[f"{arm}_observable"] += accepts(score)
                counts[f"{arm}_exact"] += exact
                counts[f"{arm}_pass"] += passed
                counts[f"{arm}_predicted_profiles"] += sum(map(len, forecast))
                counts[f"{arm}_predicted_correct"] += result["exact_profile_count"]
            else:
                assert expected["selected_profiles"] is None
            row["arms"][arm] = result
    lower = {arm: counts[f"{arm}_pass"] for arm in c.ARMS}
    upper = {arm: lower[arm] + counts["unknown"] for arm in c.ARMS}
    qualified = lower["plant"] >= 12 and max(upper["swap"], upper["rotation"]) <= 1
    ruled_out = upper["plant"] < 12 or max(lower["swap"], lower["rotation"]) > 1
    verdict = "TOOL" if qualified else "NOTHING" if ruled_out else "UNCLEAR"
    c.save(c.receipt(cohort, "grade"), {
        "started_utc": started, "ended_utc": c.utc(), "wall_seconds": perf_counter() - wall,
        "verdict": verdict, "lower_pass_counts": lower, "upper_pass_counts": upper, "counts": dict(counts),
        "tiny_radius_oracles": tiny_radius, "witness_count_histogram": dict(witnesses_count), "packets": records,
    })
    print(verdict, lower, dict(counts), dict(witnesses_count), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cohort", choices=("main",))
    grade(parser.parse_args().cohort)
