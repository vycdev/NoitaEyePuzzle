"""Use the fixed W049 source law to rank nearby training-legal charts."""

import argparse
from collections import Counter
from fractions import Fraction
from time import perf_counter

import ambiguity
import experiment as base
import followup


DATASET = "likelihood"


def denominator(bodies, phase, chart):
    perfect = imperfect = edges = starts = 0
    labels = Counter()
    for body in bodies:
        classes = [chart[label] for label in body]
        previous = None
        for cls in classes:
            labels[(cls, cls == previous)] += 1
            previous = cls
        triplets = range(phase, len(body) - 2, 3)
        body_imperfect = sum(len(set(classes[cell:cell + 3])) == 2 for cell in triplets)
        imperfect += body_imperfect
        perfect += len(triplets) - body_imperfect
        starts += body_imperfect > 0
        edges += len(body) - 3 * len(triplets)
    result = 9 ** perfect * 18 ** imperfect * 3 ** (starts + edges)
    for (cls, same), count in labels.items():
        result *= (base.SIZES[cls] - same) ** count
    return result


def rational(bodies, phase, chart):
    probability = Fraction(1)
    for body in bodies:
        classes = [chart[label] for label in body]
        starts = set(range(phase, len(body) - 2, 3))
        covered = {cell + offset for cell in starts for offset in range(3)}
        seen_imperfect = False
        for cell, cls in enumerate(classes):
            if cell not in covered:
                probability *= Fraction(1, 3)
            elif cell in starts:
                counts = Counter(classes[cell:cell + 3])
                if len(counts) == 3:
                    probability *= Fraction(2, 3) * Fraction(1, 6)
                else:
                    assert sorted(counts.values()) == [1, 2]
                    probability *= Fraction(1, 3) * Fraction(1, 2) * Fraction(1, 3)
                    if not seen_imperfect:
                        probability *= Fraction(1, 3)
                        seen_imperfect = True
            possible_labels = base.SIZES[cls]
            if cell and classes[cell - 1] == cls:
                possible_labels -= 1
            probability *= Fraction(1, possible_labels)
    return probability


def rerank(bodies, phase, chart):
    candidates = ambiguity.radius_two(chart, base.SIZES)
    triplets = ambiguity.triplet_labels(bodies, phase)
    scores = {
        candidate: denominator(bodies, phase, candidate)
        for candidate in candidates if ambiguity.recurrence(triplets, candidate)
    }
    initial = tuple(chart)
    choice = min(scores, key=lambda candidate: (scores[candidate], candidate))
    for key in {initial, choice}:
        assert base.valid(base.split_score(bodies, phase, key))
        assert rational(bodies, phase, key) == Fraction(1, scores[key])
    return {
        "chart": choice, "candidate_count": len(candidates), "training_witnesses": len(scores),
        "equally_likely_maxima": sum(score == scores[choice] for score in scores.values()),
        "probability_ratio_to_first": str(Fraction(scores[initial], scores[choice])),
        "changed": choice != initial,
    }


def select():
    started, wall = base.utc(), perf_counter()
    sat = followup.read_sat_selections(DATASET)
    source = base.GENERATED / "likelihood_training.json"
    assert base.digest(source) == sat["training_sha256"]
    training = base.load_json(source)
    results = {}
    for packet, predicted in sat["packets"].items():
        last = followup.witness(predicted["attempts"], training[packet])
        row = {"status": last["status"], "phase": last["phase"]}
        if last["status"] == "sat":
            last_chart = last["chart"]
            row.update(rerank(training[packet], last["phase"], last_chart), first_chart=last_chart)
        results[packet] = row
    path = base.RESULTS / "likelihood_rerank_selection.json"
    base.save_json(path, {
        "started_utc": started, "sealed_utc": base.utc(), "wall_seconds": perf_counter() - wall,
        "training_sha256": base.digest(source), "prediction": base.PREDICTION,
        "method": "maximum exact W049 training likelihood in radius two of any chart renaming",
        "packets": results,
    })
    base.save_json(base.RESULTS / "likelihood_rerank_seal.json",
                   {"selection_sha256": base.digest(path), "sealed_utc": base.utc()})
    print(f"Sealed {len(results)} paired chart decisions", flush=True)


def evaluate(bodies, phase, chart):
    score = base.split_score(bodies, phase, chart)
    return {"result": score, "pass": base.passes(score)}


def diagnostic():
    training, holdout, answers = (
        base.load_json(base.GENERATED / f"fresh_{name}.json") for name in ("training", "holdout", "answers")
    )
    id_ = "f08"
    proof = followup.read_sat_selections("fresh")["packets"][id_]["attempts"][-1]
    proposed = rerank(training[id_], proof["phase"], proof["chart"])
    truth = base.canonical(answers[id_]["chart"])
    assert rational(training[id_], proof["phase"], truth) == Fraction(
        1, denominator(training[id_], proof["phase"], truth)
    )
    return {
        **proposed,
        "known_chart_is_chosen": truth == proposed["chart"],
        "probability_ratio_for_true_chart_to_first": str(Fraction(
            denominator(training[id_], proof["phase"], proof["chart"]),
            denominator(training[id_], proof["phase"], truth),
        )),
        "first_holdout": evaluate(holdout[id_], proof["phase"], proof["chart"]),
        "reranked_holdout": evaluate(holdout[id_], proof["phase"], proposed["chart"]),
    }


def grade():
    path = base.RESULTS / "likelihood_rerank_selection.json"
    seal = base.load_json(base.RESULTS / "likelihood_rerank_seal.json")
    assert seal["selection_sha256"] == base.digest(path)
    selected = base.load_json(path)
    assert selected["prediction"] == base.PREDICTION
    raw = {}
    for name, metadata in base.load_json(base.RESULTS / "likelihood_inputs.json")["fingerprints"].items():
        target = base.GENERATED / f"likelihood_{name}.json"
        assert metadata["sha256"] == base.digest(target) and metadata["bytes"] == target.stat().st_size
        raw[name] = base.load_json(target)
    assert selected["training_sha256"] == base.digest(base.GENERATED / "likelihood_training.json")
    counts, records, pairs = Counter(), {}, {}
    for packet, pred in selected["packets"].items():
        answer = raw["answers"][packet]
        labels = raw["training"][packet] + raw["holdout"][packet]
        true_chart, true_phase = answer["chart"], answer["phase"]
        assert tuple(map(len, labels)) == base.LENGTHS
        followup.assert_no_double(labels)
        assert [[true_chart[label] for label in body] for body in labels] == answer["classes"]
        oracle = base.split_score(raw["holdout"][packet], true_phase, true_chart)
        arm, status = answer["arm"], pred["status"]
        pairs.setdefault(answer["pair"], {})[arm] = answer
        row = {"arm": arm, "pair": answer["pair"], "status": status, "true_phase": true_phase}
        if arm == "plant":
            assert base.valid(oracle)
            control = raw["reset"][packet]
            followup.assert_no_double(control["holdout"])
            assert [[control["chart"][label] for label in body] for body in control["holdout"]] == answer["classes"][6:]
            assert base.split_score(control["holdout"], true_phase, control["chart"]) == oracle
        targets = {arm: raw["holdout"][packet]}
        if packet in raw["reset"]:
            targets["reset"] = raw["reset"][packet]["holdout"]
        for target, heldout in targets.items():
            counts[f"{target}_{status}"] += 1
            if status != "sat":
                continue
            before = evaluate(heldout, pred["phase"], pred["first_chart"])
            after = evaluate(heldout, pred["phase"], pred["chart"])
            row[target] = {"first": before, "reranked": after}
            counts[f"{target}_first_pass"] += before["pass"]
            counts[f"{target}_reranked_pass"] += after["pass"]
            counts[f"{target}_new_pass"] += not before["pass"] and after["pass"]
            counts[f"{target}_lost_pass"] += before["pass"] and not after["pass"]
        if status == "sat":
            row.update(
                changed=pred["changed"], ratio=pred["probability_ratio_to_first"],
                chart_distance_to_plant=len(ambiguity.distance(pred["chart"], true_chart)),
                first_chart_distance_to_plant=len(ambiguity.distance(pred["first_chart"], true_chart)),
            )
            counts[f"{arm}_changed"] += row["changed"]
        records[packet] = row
    for two in pairs.values():
        p, n = two["plant"], two["null"]
        assert p["chart"] == n["chart"] and p["phase"] == n["phase"]
        matched, renamed = base.match_patterns(p["classes"], n["classes"], p["phase"])
        counts["matched_triplet_profiles"] += matched
        counts["renamed_imperfect_triplets"] += renamed
    portfolios = {}
    for mode in ("first", "reranked"):
        intervals = {
            arm: [counts[f"{arm}_{mode}_pass"], counts[f"{arm}_{mode}_pass"] + counts[f"{arm}_unknown"]]
            for arm in (*base.ARMS, "reset")
        }
        lower, upper = intervals["plant"]
        certain = lower >= 7 and all(intervals[arm][1] <= 1 for arm in ("null", "reset"))
        possible = upper >= 7 and all(intervals[arm][0] <= 1 for arm in ("null", "reset"))
        portfolios[mode] = {"intervals": intervals, "status": "qualified" if certain else "unknown" if possible else "failed"}
    base.save_json(base.RESULTS / "likelihood_grade.json", {
        "graded_utc": base.utc(), "counts": dict(counts), "arms": portfolios,
        "packets": records, "retrospective_f08": diagnostic(),
    })
    print(portfolios, flush=True)


def grade_with_replication():
    import spectral_replicate

    if not (base.RESULTS / "spectral_replicate_seal.json").exists():
        spectral_replicate.select()
    grade()
    spectral_replicate.grade()


if __name__ == "__main__":
    commands = {
        "generate": lambda: followup.fresh_generate(DATASET, "l", 18200, 6718400, 6718500, 6718600),
        "fit": lambda: followup.sat_select(DATASET), "rerank": select, "grade": grade_with_replication,
    }
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=commands)
    commands[parser.parse_args().command]()
