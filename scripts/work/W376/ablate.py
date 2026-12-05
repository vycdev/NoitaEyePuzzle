"""Use the sealed primary cohort to diagnose which supplied component helps."""

from pathlib import Path
from statistics import mean
import sys
from time import perf_counter

from replay import graded_rows, half_scores, origins, phase_counts, replay_matrices, symbolic
from predictor import CPU_CAP, Capped, cpu, lex_match, matrices, remaining, solve
from protocol import BULK, LABELS, LENGTHS, OFFSET, PHASES, PREFIX, RESULTS, cut, read, sha, store
from replay_infer350 import verify_proof, witness_value

ABLATIONS = ("common_reset", "true_starts", "true_pairs")
SOURCE = Path(__file__)


def fixed_start(table, mask, deadline):
    vertices = tuple(range(PHASES))
    objective, initial, proof = solve(table, vertices, deadline)
    pairs, rejections = lex_match(table, initial, objective, deadline)
    return {"mask": mask, "pairs": pairs, "objective": objective, "proof": proof, "lex": rejections}


def select():
    began = perf_counter()
    launch = read(RESULTS / "primary_score_seal.json")
    assert sha(RESULTS / "primary_scores.json") == launch["scores_sha256"]
    generation = read(RESULTS / "primary_generation.json")
    answer_path = BULK / "primary_answers.json"
    train_path = BULK / "primary_training.json"
    assert sha(answer_path) == generation["sha256"][answer_path.name]
    assert sha(train_path) == generation["sha256"][train_path.name]
    training = {row["id"]: row["panels"] for row in read(train_path)}
    selections = {}
    source = read(answer_path)
    for case in source:
        if case["status"] != "complete":
            continue
        for token in case["tickets"].values():
            initial = cpu()
            deadline = initial + CPU_CAP
            try:
                weights, digest = matrices(training[token], PHASES, LABELS, PREFIX, OFFSET, deadline)
                mask = case["mask"]
                outcomes = {"common_reset": fixed_start(weights[0], 0, deadline),
                            "true_starts": fixed_start(weights[mask], mask, deadline)}
                pairs = case["pairing"]
                score, winner = min((-witness_value(matrix, pairs), j) for j, matrix in enumerate(weights))
                outcomes["true_pairs"] = {"mask": winner, "pairs": pairs, "objective": -score}
                remaining(deadline)
                selections[token] = {"status": "complete", "variants": outcomes, "weights_sha256": digest}
            except Capped as error:
                selections[token] = {"status": "cap", "reason": str(error)}
            selections[token]["cpu_seconds"] = cpu() - initial
    result = BULK / "ablation_selection.json"
    store(result, selections)
    store(RESULTS / "ablation_seal.json", {"seconds": perf_counter() - began,
          "selection_sha256": sha(result), "answer_sha256": sha(answer_path), "train_sha256": sha(train_path),
          "selector_sha256": sha(SOURCE), "complete": sum(
              row["status"] == "complete" for row in selections.values())})
    print(f"Sealed {len(selections)} component ablations")


def check_fixed_mask(table, row):
    vertices = list(range(PHASES))
    target = row["objective"]
    assert witness_value(table, row["pairs"]) == target
    verify_proof(table, row["proof"], vertices, target)
    assert len(row["lex"]) == PHASES // 2
    for pair, rejections in zip(row["pairs"], row["lex"]):
        a, b = pair
        assert a == vertices[0] and b in vertices
        choices = [other for other in vertices[1:] if other < b]
        assert len(choices) == len(rejections)
        for other, proof in zip(choices, rejections):
            tail = [p for p in vertices if p not in (a, other)]
            bound = target - table[a][other] - 1
            if proof[0] == "exact":
                assert proof[1] <= bound
                induced = [[table[r][p] for p in tail] for r in tail]
                verify_proof(induced, proof[2], list(range(len(tail))), proof[1])
            else:
                verify_proof(table, proof, tail, bound)
        target -= table[a][b]
        vertices = [p for p in vertices if p not in (a, b)]
    assert not vertices and target == 0


def with_e1_removed(training, holdout, mask, pairs):
    phase = origins(mask, OFFSET)[1:]
    fitting = phase_counts(training[1:], phase, [PREFIX] * 8, PHASES)
    validation = phase_counts(holdout[1:], phase, list(map(cut, LENGTHS[1:])), PHASES)
    separate = symbolic(fitting, validation, [(r,) for r in range(PHASES)], LABELS)
    pooled = symbolic(fitting, validation, pairs, LABELS)
    return [{n: use for n, use in score.items() if use} for score in (separate, pooled)]


def compare_variants(train, test, variants, mask, pairs):
    released = {}
    for name in ABLATIONS:
        variant = variants[name]
        probabilities, count = half_scores(train, test, origins(variant["mask"], OFFSET), variant["pairs"])
        released[name] = {"mask": variant["mask"], "pairs_correct": len(
            set(map(tuple, pairs)) & set(map(tuple, variant["pairs"]))),
            "starts_correct": 8 - bin(variant["mask"] ^ mask).count("1"),
            "separate": probabilities[0] / count, "pooled": probabilities[1] / count}
    return released


def audit():
    began = perf_counter()
    train, test, primary, _ = graded_rows("primary", OFFSET)
    manifest = read(RESULTS / "ablation_seal.json")
    choices_path = BULK / "ablation_selection.json"
    assert sha(choices_path) == manifest["selection_sha256"]
    selector = SOURCE if sha(SOURCE) == manifest["selector_sha256"] else BULK / "ablate_first_launch.py"
    assert sha(selector) == manifest["selector_sha256"]
    assert sha(BULK / "primary_answers.json") == manifest["answer_sha256"]
    assert sha(BULK / "primary_training.json") == manifest["train_sha256"]
    choices = read(choices_path)
    cases, totals = [], {}
    for case in read(BULK / "primary_answers.json"):
        if case["status"] != "complete":
            continue
        lang, mask, pairs = case["language"], case["mask"], case["pairing"]
        truth = set(map(tuple, pairs))
        for arm, token in case["tickets"].items():
            selected = choices[token]
            row = {"language": lang, "index": case["index"], "arm": arm, "status": selected["status"],
                   "cpu_seconds": selected["cpu_seconds"]}
            cases.append(row)
            if selected["status"] != "complete" or primary[token]["status"] != "complete":
                row["status"] = "incomplete"
                continue
            weights, digest = replay_matrices(train[token], PHASES, LABELS, PREFIX, OFFSET)
            assert digest == selected["weights_sha256"]
            options = selected["variants"]
            assert options["common_reset"]["mask"] == 0 and options["true_starts"]["mask"] == mask
            for name, anchor in (("common_reset", 0), ("true_starts", mask)):
                check_fixed_mask(weights[anchor], options[name])
            score, candidate = min((-witness_value(m, pairs), i) for i, m in enumerate(weights))
            assert options["true_pairs"] == {"mask": candidate, "pairs": pairs, "objective": -score}
            row["measures"] = compare_variants(train[token], test[token], options, mask, pairs)

            selected_start, selected_pair = primary[token]["start_mask"], primary[token]["matching"]
            flipped_start = selected_start ^ 255
            flipped_pair = sorted(sorted((r + OFFSET) % PHASES for r in pair) for pair in selected_pair)
            assert (with_e1_removed(train[token], test[token], selected_start, selected_pair) ==
                    with_e1_removed(train[token], test[token], flipped_start, flipped_pair))
            fitted, count = half_scores(train[token], test[token], origins(selected_start, OFFSET), selected_pair)
            flipped, _ = half_scores(train[token], test[token], origins(flipped_start, OFFSET), flipped_pair)
            oracle, _ = half_scores(train[token], test[token], origins(mask, OFFSET), pairs)
            row.update(joint_pooled=fitted[1] / count, oracle_pooled=oracle[1] / count,
                       anchored_minus_flipped=(fitted[1] - flipped[1]) / count,
                       starts_exact=(selected_start == mask), relative_starts_exact=mask in (selected_start, flipped_start),
                       pairs_correct=len(truth & set(map(tuple, selected_pair))),
                       flipped_pairs_correct=len(truth & set(map(tuple, flipped_pair))),
                       exact_in_same_orientation=(selected_start == mask and truth == set(map(tuple, selected_pair))
                                                  or flipped_start == mask and truth == set(map(tuple, flipped_pair))))
            totals.setdefault((lang, arm), []).append(row)

    summary = {}
    for (lang, arm), rows in totals.items():
        summary[f"{lang}_{arm}"] = {"tickets": len(rows),
            "joint_nats": mean(row["joint_pooled"] for row in rows),
            "oracle_nats": mean(row["oracle_pooled"] for row in rows),
            "relative_exact": sum(row["relative_starts_exact"] for row in rows),
            "anchored_exact": sum(row["starts_exact"] for row in rows),
            "relative_exact_with_pairs": sum(row["exact_in_same_orientation"] for row in rows),
            "orientation_gain": mean(row["anchored_minus_flipped"] for row in rows),
            "variants": {variant: {"nats": mean(row["measures"][variant]["pooled"] for row in rows),
                                    "better_than_joint": sum(row["measures"][variant]["pooled"] > row["joint_pooled"] + 1e-12
                                                             for row in rows),
                                    "exact_starts": sum(row["measures"][variant]["starts_correct"] == 8 for row in rows),
                                    "exact_pairs": sum(row["measures"][variant]["pairs_correct"] == 17 for row in rows)}
                         for variant in ABLATIONS}}
    store(RESULTS / "ablation_audit.json",
          {"summary": summary, "cases": cases, "seconds": perf_counter() - began,
           "orientation_symbolic_ties_without_e1": sum(len(rows) for rows in totals.values())})
    print(summary)


if __name__ == "__main__":
    {"select": select, "audit": audit}[sys.argv[1]]()
