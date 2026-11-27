"""Train and validate the release-position rule and publish the revised supply."""

from collections import Counter
from copy import deepcopy
from itertools import product
from math import exp, log
import argparse

from cc1886_chart import BASE, OUT, ROOT, Chart, candidate_features, detectors, edge_of, write
from cc1886_run import STRATA, check, cpu, event
from es1884_build import committed_rows, partition_report
from es1884_load import digest, letter_records, load_eye, pin, read
from es1884_recipe import project_practice as project_1884
from fs1883_geometry import trim
from es1884_rebuild import WINDOW_FIELDS, windows_by_id
from fs1883_sources import rng

GRID = (0, 0.125, 0.25, 0.5, 1)
DISTANCE_CAP = 12
SPLIT_SALT = "cc1886/v1/position-holdout"


def probabilities(candidates, weights):
    if not candidates:
        return []
    masses = []
    for item in candidates:
        edge_distance = min(item["edge_distance"], DISTANCE_CAP)
        arrow_distance = item["arrow_distance"]
        arrow_distance = DISTANCE_CAP if arrow_distance is None else min(arrow_distance, DISTANCE_CAP)
        masses.append(exp(-weights[0] * edge_distance - weights[1] * arrow_distance))
    total = sum(masses)
    return [m / total for m in masses]


def split():
    suites = [read(OUT / f"MAIN_{lang.upper()}_{law.upper()}.json") for lang, law in STRATA]
    rows = [(sample["label"], sample["selected"]) for suite in suites
            for sample in suite["cases"] if sample["selected"]["geometry"] and sample["selected"]["conflict"]]
    rows.sort(key=lambda item: digest([SPLIT_SALT, item[0]]))
    half = len(rows) // 2
    for name, group in (("TRAIN", rows[:half]), ("HOLDOUT", rows[half:])):
        features = {label: row["releases"] for label, row in group}
        answers = {label: dict(wrong_edges=len(row["false_edges"]), true=row["true_release_indices"])
                   for label, row in group}
        write(f"{name}_FEATURES.json", features, compact=True)
        write(f"{name}_ANSWERS.json", answers, compact=True)
    return len(rows)


def correct_index(answer):
    if answer["wrong_edges"] == len(answer["true"]) == 1:
        return answer["true"][0]
    return None


def metrics(features, answers, weights):
    accuracy, log_loss, expected_correct = 0., 0., 0.
    eligible = 0
    for label, candidates in features.items():
        correct = correct_index(answers[label])
        if correct is None:
            continue
        eligible += 1
        probs = probabilities(candidates, weights)
        top = [i for i, p in enumerate(probs) if p == max(probs)]
        accuracy += (1 / len(top)) if correct in top else 0
        log_loss -= log(probs[correct])
        expected_correct += probs[correct]
    return dict(conflicts=len(features), eligible=eligible, correct_credit=accuracy,
                tie_aware_accuracy=accuracy/eligible if eligible else None,
                all_conflict_accuracy=accuracy/len(features) if features else None,
                mean_log_loss=log_loss/eligible if eligible else None,
                mean_probability_at_truth=expected_correct/eligible if eligible else None)


def fit():
    count = split()
    features = read(OUT / "TRAIN_FEATURES.json")
    answers = read(OUT / "TRAIN_ANSWERS.json")
    models = [(metrics(features, answers, weights), weights) for weights in product(GRID, repeat=2)]
    trained, weights = min(models, key=lambda x: (x[0]["mean_log_loss"] or 0., sum(x[1]), x[1]))
    holdout = read(OUT / "HOLDOUT_FEATURES.json")
    predictions = {label: probabilities(candidates, weights) for label, candidates in holdout.items()}
    write("FITTED_RULE.json", dict(position_weights=weights, train=trained,
                                  train_uniform=metrics(features, answers, (0, 0)),
                                  geometry_conflicts=count, held_out_probabilities=predictions,
                                  holdout_feature_pin=pin(OUT / "HOLDOUT_FEATURES.json")))


def validate():
    rule = read(OUT / "FITTED_RULE.json")
    assert pin(OUT / "HOLDOUT_FEATURES.json") == rule["holdout_feature_pin"]
    features = read(OUT / "HOLDOUT_FEATURES.json")
    answers = read(OUT / "HOLDOUT_ANSWERS.json")
    weights = rule["position_weights"]
    assert {k: probabilities(v, weights) for k, v in features.items()} == rule["held_out_probabilities"]
    tested = metrics(features, answers, weights)
    baseline = metrics(features, answers, (0, 0))
    better = (tested["eligible"] > 0 and tested["tie_aware_accuracy"] > baseline["tie_aware_accuracy"]
              and tested["mean_log_loss"] < baseline["mean_log_loss"])
    write("RELEASE_RULE.json", dict(scheme="exp(-w_edge * capped_edge_distance - w_arrow * capped_arrow_distance)",
                                   distance_cap=DISTANCE_CAP, weight_grid=GRID, split_salt=SPLIT_SALT,
                                   scope="Conditional on one false pair, included among the single chart releases",
                                   trained_weights=weights, adopted_weights=weights if better else (0, 0),
                                   adopted=better, holdout=tested, holdout_uniform=baseline,
                                   fit=pin(OUT / "FITTED_RULE.json"),
                                   adoption_rule="Both higher tie-aware accuracy and lower mean log loss than uniform on eligible held-out decks."))


def revise_eye():
    original = load_eye(verify_receipts=True)
    base_chart = read(BASE / "TRIMMED_CHART.json")
    rule = read(OUT / "RELEASE_RULE.json")
    source = original["header"]["receipts"]["glyphs"]
    _, rows = committed_rows((ROOT / source["path"]).read_bytes())
    windows = windows_by_id(trim([tuple(w[k] for k in WINDOW_FIELDS) for w in original["windows"]]))
    records = [r for r in original["constraints"] if r["class"] == "window"]
    records_by_id = {r["id"]: r for r in records}
    cells = {edge_of(r): r["window_ids"] for r in records}
    approved = {edge_of(r): r["record"] for r in base_chart["single_release_survivors"]}
    candidates = candidate_features(rows, windows, cells, base_chart["minimum_conflicting_trimmed_windows"],
                                    sorted(approved))
    probs = probabilities(candidates, rule["adopted_weights"])
    ranking = [dict(row, record=approved[row["edge"]], probability=p)
               for row, p in zip(candidates, probs, strict=True)]
    ranking.sort(key=lambda row: (-row["probability"], row["record"]))
    for k, row in enumerate(ranking, 1):
        row["rank"] = k
    top = ranking[0]
    dropped = records_by_id[top["record"]]

    revised = deepcopy(original)
    revised["constraints"] = [r for r in original["constraints"] if r["id"] != dropped["id"]]
    revised["header"]["chart_release"] = dict(
        source_step=1886, base_bundle=pin(BASE / "EYE_SUPPLY.json"), rule=pin(OUT / "RELEASE_RULE.json"),
        ranked_single_releases=ranking, released_record=dropped, chart_consistent=True,
        coordinates="Zero based after stripping the first glyph",
        conditional_single_break_bounds={"E4": [66, 75], "E5": [67, 76]},
        practice_policy="weighted" if rule["adopted"] else "uniform",
        representative_tie_break="First record ID among equal probabilities.",
        probability_scope=rule["scope"],
        interpretation="Release is an optional assertion removed from this branch. Chart consistency is necessary under common reset and fixed actions.")
    chart_header = revised["header"]["trimmed_chart"]
    chart_header["active_minimum_window_errors"] = 0
    chart_header["active_chart_consistent"] = True

    native = detectors()
    chart = Chart(rows, native)
    assert not chart.passes(list(cells))
    survivors = [r["id"] for r in records if chart.passes([e for e in cells if e != edge_of(r)])]
    assert survivors == sorted(approved.values())
    assert chart.passes([edge_of(r) for r in revised["constraints"] if r["class"] == "window"])
    assert letter_records(original) == letter_records(revised)
    hard_classes = {r["class"] for r in revised["constraints"] if r["treatment"] == "hard"}
    assert digest(partition_report(revised["constraints"], hard_classes)) == digest(
        original["header"]["hard_letter_partition"])
    write("EYE_SUPPLY_R.json", revised, compact=True)
    assert load_eye(OUT / "EYE_SUPPLY_R.json", verify_receipts=True) == read(OUT / "EYE_SUPPLY_R.json")
    write("RECIPE_R.json", dict(base_recipe=pin(BASE / "RECIPE.json"), base_bundle=pin(BASE / "EYE_SUPPLY.json"),
                               repaired_bundle=pin(OUT / "EYE_SUPPLY_R.json"), release_rule=pin(OUT / "RELEASE_RULE.json"),
                               practice_adapter="scripts/cc1886_release.py:project_practice",
                               practice_release_policy="weighted" if rule["adopted"] else "uniform",
                               use="Use the original bundle and calibrated release distribution when planting practice errors. Load the repaired bundle for the representative chart-compatible Eye branch."))
    write("STAGE3.json", dict(loader="es1884_load.load_eye(verify_receipts=True)", records=len(revised["constraints"]),
                             retained_window_edges=len(records)-1, rereleased_all_trials=len(records),
                             verified_single_releases=survivors, top=top,
                             bundle=pin(OUT / "EYE_SUPPLY_R.json"), recipe=pin(OUT / "RECIPE_R.json"),
                             all_retained_window_edges_chart_consistent=True,
                             hard_letter_classes=revised["header"]["hard_letter_partition"]["classes"]))


def project_practice(plaintext, seed, alphabet=None, **kwargs):
    """Use the original window assertions when planting the known synthetic error."""
    from fs1883_sources import ALPHABET

    original = load_eye()
    revised = load_eye(OUT / "EYE_SUPPLY_R.json")
    release = revised["header"]["chart_release"]
    if release["practice_policy"] == "weighted" and kwargs.get("window_mode", "eye_consistent") == "eye_consistent":
        choices = release["ranked_single_releases"]
        generator = rng(f"cc1886/practice-release/{seed}")
        chosen, = generator.choices([c["record"] for c in choices], [c["probability"] for c in choices])
        original["header"]["trimmed_chart"]["single_error_chart_compatible"] = [chosen]
    return project_1884(plaintext, seed, original, ALPHABET if alphabet is None else alphabet, **kwargs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("fit", "validate", "revise_eye"))
    command = parser.parse_args().command
    check()
    event(f"{command}_start")
    status = "failed"
    try:
        globals()[command]()
        status = "complete"
    finally:
        event(f"{command}_checkpoint", status=status, command_cpu_seconds=round(cpu(), 5))


if __name__ == "__main__":
    main()
