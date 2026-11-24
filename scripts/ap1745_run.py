"""Freeze, score and check the ARROWPRIOR1745 practice comparison."""

import hashlib
import os
import random
import subprocess
import sys

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                 "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS", "RAYON_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
import scipy
from scipy.special import softmax

from ap1745_inputs import (BOOKS, CARDS, OUT, ROOT, START, WORK, awake, clock, paired_cells, pin,
                           plant, read, replay_eyes, stage0, window_coordinates, write)
from ap1745_model import (ARROW_SLOT, BASE_SLOT, FIRST, NEAR, RIDGE, SHAPE, features, fit, grade,
                          predict, shape_in_window)

TRAIN = 60  # Per language, per movement law.
TEST = 5
MARGIN = 0.3
POWER = 8
MAX_NULL = 1
FRACTIONS = (0.125, 0.25, 0.5, 0.75, 1.0)
MODELS = ("baseline", "arrow")
CONTROLS = {"standard": 0, "reader_biased": 26}
UPSTREAM = ("sd1716_packets.py", "ds1484_packets.py", "rr1702_inputs.py", "ws1709_generate.py",
            "tq1283_common.py", "eg1279_common.py", "eg1279_generator.py", "eg1279_priors.py",
            "nj1606_common.py", "fm1577_common.py", "digitmap_1740.py", "digitmap_1740_run.py",
            "da1743_inputs.py")
OWN = ("ap1745_inputs.py", "ap1745_model.py", "ap1745_run.py")


def case_specs(split):
    for lang_id, lang in enumerate(("en", "fi")):
        for index in range(TRAIN if split == "train" else TEST):
            seed = 1_745_000_000 + (100_000 if split == "test" else 0) + 10_000 * lang_id + 10 * index
            yield dict(id=f"{lang}-{index:02d}", book=f"{lang}_{split}", source_seed=seed,
                       key_seed=seed + 1, shuffle_seed=seed + 2, marker_seed=seed + 3)


def protocol():
    clock("stage1_begin")
    from sd1716_packets import GEOMETRY, source_info

    files = [pin(ROOT / "scripts" / p) for p in (*OWN, *UPSTREAM)]
    geometry = read(GEOMETRY)
    branches = window_coordinates()
    geometry_windows = geometry["S3"]["windows"]
    assert all(w["offset"] == w["t"] - w["s"] for w in geometry_windows)
    assert [{k: w[k] for k in ("id", "i", "j", "s", "t", "n")} for w in geometry_windows] == branches["primary"]
    books = {name: source_info(ROOT / value)[1] for name, value in BOOKS.items()}
    assert len({row["normalized_sha256"] for row in books.values()}) == len(BOOKS)
    write(OUT / "PROTOCOL.json", dict(
        status="FROZEN_BEFORE_PRACTICE_SCORING", code=files, geometry=pin(GEOMETRY),
        stage0=pin(OUT / "STAGE0.json"), books=books, workers=1, cards=83, messages=geometry["lengths"],
        versions=dict(python=sys.version.split()[0], numpy=np.__version__, scipy=scipy.__version__),
        primary="18 literal S3 windows imposed by restoring the generator's two pre-edit letters. "
                "The 12-window backbone and 26 explicit repaired runs are descriptive branches on a pass.",
        model="Step 1716 generator from the 1737/1739 solver line, floor(83*j/27), emit then advance "
              "and apply the letter move, reset every body. Shared opening tree and fixed background from 1279. "
              "One retained planted draw per seed, using the generator's built-in bounded retry.",
        features=dict(baseline_unary=FIRST, baseline_candidate=BASE_SLOT, appended_graph_unary=SHAPE,
                      appended_graph_candidate=ARROW_SLOT,
                      framing="Zero-based body positions, absent time 137; fixed per-body first occurrences. "
                      "Count every cell for timings, one instance per window for degree and transport, "
                      "and pool distinct edges for connectivity. Self arrows are included. Unary inputs "
                      "use log1p. Fixed 17-cell timing bins with eight bins total. Uses no glyph digits, "
                      "raw label IDs or plaintext. Relative-time phase assumes straight advance as a proxy, "
                      "including shifted neighbor first-time evidence on nonself arrows."),
        predictor=dict(rule="L2-regularized 83-way multinomial logit fit by L-BFGS-B to mean log loss; "
                            "separate slot weights on unary input, shared weights on candidate input. "
                            "Scale from training only. Same procedure for both models and controls. "
                            "Cards ranked independently; no forced matching.",
                       ridge=RIDGE, maxiter=250),
        targets=dict(primary="Zero-based physical reset slot for all 83 cards, including any unobserved cards.",
                     secondary="Distance <1 slot from the closest floor reader at reset (27 positives). "
                               "Sum model probabilities for reader slots and report AUC and Brier score. "
                               "Distance <=1 would cover 81/83 and is not used.",
                     replaced="Reset position replaces step 1743's occupancy target; occupancy equals ciphertext count."),
        metrics=dict(primary="Per-deck mean log rank of actual slot, expected log rank for ties rounded "
                             "to 10 decimal places; top-10 coverage fractionally resolves ties.",
                     uniform="Mean log rank under equal weights on all 83 positions; baseline beats uniform "
                             "if the improvement is at least the same margin."),
        decision=dict(margin_nats=MARGIN, held_out_passes_min=POWER, shuffled_passes_max=MAX_NULL,
                      rule="Require >=8/10 standard decks to improve over the baseline by >=0.3 nats, "
                           "<=1/10 truth-shuffled, plus identical power/null thresholds in the physical "
                           "reader-biased control. Any gate failure blocks Eye scoring."),
        cohorts=dict(train=list(case_specs("train")), test=list(case_specs("test")),
                     isolation="Training and held-out books differ in each language. The feature and seed "
                               "rule is pushed before drawing. Holdout score matrices for all scheduled arms "
                               "are saved and hashed before the evaluator reads held-out reset truth."),
        controls=dict(shuffle="Permute all 83 reset truths once within each held-out deck, applying "
                              "the same permutation to both models and their near-reader grades.",
                      physical="Pair each normal source and reset with a second legal deck. Replace all "
                               "26 nonzero-letter rows with two transpositions per row. Each extra move's "
                               "four physical source positions are uniformly drawn among the 27 reader sites. "
                               "The post-read advance still applies; row 0 stays identity. Fit and score "
                               "this arm separately, using the same model and labels as its matched deck.",
                      marker_ladder="Separate power diagnostic, with no physical power credit. In the "
                                    "reader-biased arm, add 32 synthetic incidences to one existing "
                                    "outgoing timing bin for each randomly selected card. Bin = "
                                    "2*(true slot // 21)+is_reader. Selection uses nested per-card uniforms "
                                    "at the five listed fractions. Fit and seal before revealing test truth. "
                                    "Smallest detectable scale is the lowest tested fraction passing both thresholds.",
                      marker_fractions=FRACTIONS),
        eye_policy="No Eye predictions until the practice gate passes. No plaintext recovery or fitted "
                   "Eye key. Rank the 18-window branch and place secondary branches beside corresponding "
                   "practice coverage. Only read eligible graded EN0 material from the exact lane-1 archive. "
                   "A synthetic coverage estimate is conditional on the sampled generator, not an Eye probability."))
    clock("stage1_rule_written")


def published_protocol():
    rule_path = OUT / "PROTOCOL.json"
    rule = read(rule_path)
    for expected in (*rule["code"], rule["geometry"], rule["stage0"],
                     *(row["source"] for row in rule["books"].values())):
        assert pin(ROOT / expected["path"]) == expected, expected["path"]
    if OUT == START.parent:
        relative = rule_path.relative_to(ROOT)
        assert subprocess.check_output(["git", "show", f"origin/main:{relative}"], cwd=ROOT) == rule_path.read_bytes()
        revision = subprocess.check_output(["git", "log", "-1", "--format=%H", "origin/main", "--", str(relative)],
                                           cwd=ROOT, text=True).strip()
        return revision
    return "deterministic local replay"


def draw(primary, deadline):
    rows = {}
    for arm, bias in CONTROLS.items():
        rows[arm] = {}
        for split in ("train", "test"):
            cases = list(case_specs(split))
            observations, targets, power_markers, report = [], [], [], []
            for spec in cases:
                check_budget(deadline)
                cipher, truth, proof = plant(spec["id"], spec["book"], spec["source_seed"],
                                             spec["key_seed"], primary, bias=bias)
                if bias:
                    mark_rng = random.Random(spec["marker_seed"])
                    power_markers.append(dict(uniforms=[mark_rng.random() for _ in CARDS],
                                              bins=[2 * (p // 21) + int(NEAR[p]) for p in truth]))
                observations.append(cipher)
                targets.append(truth)
                report.append(dict(id=spec["id"], **proof))
            dest = WORK / f"{arm}_{split}"
            write(dest.with_suffix(".inputs.json"), observations, compact=True)
            write(dest.with_suffix(".truth.json"), targets, compact=True)
            if bias:
                write(dest.with_suffix(".markers.json"), power_markers, compact=True)
            rows[arm][split] = report
            clock("practice_draw_checkpoint", arm=arm, split=split, decks=len(cases))
    for split in ("train", "test"):
        for a, b in zip(rows["standard"][split], rows["reader_biased"][split], strict=True):
            assert a["reset_truth_sha256"] == b["reset_truth_sha256"]
            assert b["near_support"] == b["total_support"] == 104
    write(OUT / "DRAWS.json", rows, compact=True)


def observations(arm, split):
    return read(WORK / f"{arm}_{split}.inputs.json")


def targets(arm, split):
    return read(WORK / f"{arm}_{split}.truth.json")


def selected_markers(arm, split, fraction, count):
    if not fraction:
        return [None] * count
    markers = read(WORK / f"{arm}_{split}.markers.json")
    return [[tag if u < fraction else None for u, tag in zip(row["uniforms"], row["bins"], strict=True)]
            for row in markers]


def train_and_score(arm, windows, label, deadline, *, fraction=0, fixed_baseline=None):
    train_cases = observations(arm, "train")
    train_truth = np.asarray(targets(arm, "train")).ravel()
    test_cases = observations(arm, "test")
    train_rows, test_rows = ([features(case, windows, marks) for case, marks in
                             zip(cases, selected_markers(arm, split, fraction, len(cases)), strict=True)]
                            for split, cases in (("train", train_cases), ("test", test_cases)))
    models, scores = {}, {}
    for index, name in enumerate(MODELS):
        check_budget(deadline)
        if name == "baseline" and fixed_baseline is not None:
            models[name] = fixed_baseline
        else:
            x, relative = (np.concatenate([row[index][j] for row in train_rows]) for j in range(2))
            models[name] = fit(x, relative, train_truth)
        scores[name] = np.stack([predict(models[name], row[index]) for row in test_rows])
    write(WORK / f"{label}.models.json", models, compact=True)
    np.savez(WORK / f"{label}.scores.npz", **scores)
    return models, {name: matrix_digest(scores[name]) for name in MODELS}


def matrix_digest(scores):
    return hashlib.sha256(np.round(scores, 10).astype("<f8").tobytes()).hexdigest()


def check_budget(deadline):
    if awake() >= deadline:
        raise TimeoutError("The current ARROWPRIOR1745 stage reached its awake limit")


def aggregate(rows):
    rates = {"baseline_over_uniform_passes": sum(row["baseline_over_uniform"] >= MARGIN for row in rows),
             "arrow_over_baseline_passes": sum(row["improvement"] >= MARGIN for row in rows),
             "shuffled_passes": sum(row["shuffled_improvement"] >= MARGIN for row in rows)}
    return dict(rates, decks=len(rows), mean_improvement=float(np.mean([row["improvement"] for row in rows])),
                mean_shuffled_improvement=float(np.mean([row["shuffled_improvement"] for row in rows])),
                scores={name: {metric: float(np.mean([r[name][metric] for r in rows]))
                               for metric in rows[0][name]} for name in MODELS})


def grade_arm(arm, label, seal, *, fraction=0):
    with np.load(WORK / f"{label}.scores.npz", allow_pickle=False) as archive:
        matrices = {name: archive[name] for name in MODELS}
    assert seal == {name: matrix_digest(matrix) for name, matrix in matrices.items()}
    rows = []
    uniform = float(np.log(np.arange(1, len(CARDS) + 1)).mean())
    selected = selected_markers(arm, "test", fraction, len(matrices["baseline"]))
    for index, (truth, spec) in enumerate(zip(targets(arm, "test"), case_specs("test"), strict=True)):
        shuffled = random.Random(spec["shuffle_seed"]).sample(truth, len(CARDS))
        scored = {name: grade(matrix[index], truth) for name, matrix in matrices.items()}
        shuffled_scored = {name: grade(matrix[index], shuffled) for name, matrix in matrices.items()}
        base, arrow = (scored[name]["mean_log_rank"] for name in MODELS)
        sham_base, sham_arrow = (shuffled_scored[name]["mean_log_rank"] for name in MODELS)
        details = {"marked_cards": sum(mark is not None for mark in selected[index])} if fraction else {}
        rows.append(dict(id=spec["id"], **scored, shuffled=shuffled_scored, uniform_mean_log_rank=uniform,
                         baseline_over_uniform=uniform - base, improvement=base - arrow,
                         shuffled_improvement=sham_base - sham_arrow, **details))
    return dict(summary=aggregate(rows), by_language={lang: aggregate([r for r in rows if r["id"].startswith(lang)])
                                                      for lang in ("en", "fi")}, cases=rows)


def powered(summary):
    return summary["arrow_over_baseline_passes"] >= POWER and summary["shuffled_passes"] <= MAX_NULL


def audit_features(primary):
    packet = observations("standard", "test")[0]
    renamed = random.Random(17450005).sample(CARDS, len(CARDS))
    other = [[renamed[g] for g in body] for body in packet]
    for before, after in zip(features(packet, primary), features(other, primary), strict=True):
        for left, right in zip(before, after, strict=True):
            np.testing.assert_allclose(left, right[renamed], atol=1e-12, rtol=0)
    path, cycle, start, end, middle = shape_in_window({(0, 1), (1, 2), (4, 5), (5, 4), (8, 8)})
    assert path[:3].tolist() == [2, 2, 2] and path[3:].sum() == 0
    assert cycle[[4, 5]].tolist() == [2, 2] and cycle.sum() == 4
    assert start[0] == end[2] == middle[1] == 1 and start.sum() == end.sum() == middle.sum() == 1
    tie = grade(np.zeros((83, 83)), CARDS)
    assert abs(tie["top10"] - 10 / 83) < 1e-12 and tie["mean_rank"] == 42
    return dict(relabelled_glyphs=83, invariant_features=True, hand_counted_path_and_cycles=True, uniform_tie=True)


def pilot():
    elapsed = clock("stage2_begin")
    start = read(OUT / "START.json")
    deadline = start["awake_anchor"] + min(start["awake_limit_seconds"], elapsed + start["stage2_awake_limit_seconds"])
    revision = published_protocol()
    primary = window_coordinates()["primary"]
    draw(primary, deadline)
    audit = audit_features(primary)
    fits, seals = {}, {}
    for arm in CONTROLS:
        fits[arm], seals[arm] = train_and_score(arm, primary, arm, deadline)
    for fraction in FRACTIONS:
        tag = f"marker_{fraction:g}"
        _, seals[tag] = train_and_score("reader_biased", primary, tag, deadline, fraction=fraction,
                                       fixed_baseline=fits["reader_biased"]["baseline"])
    write(OUT / "SCORES_SEAL.json", dict(protocol=pin(OUT / "PROTOCOL.json"), matrices=seals,
                                         predicts_before_grading=True))
    clock("stage2_predictions_sealed", matrices=2 * len(seals))
    panels = {arm: grade_arm(arm, arm, seals[arm]) for arm in CONTROLS}
    ladder = {f"{f:g}": grade_arm("reader_biased", f"marker_{f:g}", seals[f"marker_{f:g}"], fraction=f)
              for f in FRACTIONS}
    main_powered = powered(panels["standard"]["summary"])
    physical_powered = powered(panels["reader_biased"]["summary"])
    detectable = next((f for f in FRACTIONS if powered(ladder[f"{f:g}"]["summary"])), None)
    write(OUT / "PILOT.json", dict(freeze_revision=revision, seal=pin(OUT / "SCORES_SEAL.json"),
                                   controls=audit, panels=panels, marker_diagnostic=ladder,
                                   smallest_detectable_marker_fraction=detectable,
                                   normal_gate=main_powered, physical_positive_powered=physical_powered,
                                   stage3_authorized=main_powered and physical_powered), compact=True)
    check_budget(deadline)
    clock("stage2_checkpoint", standard_pass=main_powered, physical_positive_pass=physical_powered,
          first_detectable_marker_fraction=detectable)


def archive_en0(windows, models):
    """Use the graded two-slot result to score an eligible practice miss read-only."""
    receipt = ROOT / "results/sealed83_900_1731_20261124"
    if not (receipt / "GRADE.json").is_file():
        return dict(status="SKIPPED", reason="Committed EN0 grade unavailable")
    grading = read(receipt / "GRADE.json")
    decision = read(receipt / "DECISION_en0.json")
    selection = read(receipt / "PROPOSALS_en0.json")["selection"]
    protocol = read(ROOT / grading["protocol"]["path"])
    graded = grading["plants"]["en0"]
    wrong = graded["oracle"]["wrong_reset_slots"]
    geometry = read(ROOT / protocol["framing"]["geometry"]["path"])
    retained = {frozenset(map(tuple, pair)) for pair in geometry["S3"]["retained_copy_equalities"]}
    if any(frozenset(pair) not in retained for w in windows for pair in paired_cells(w)):
        return dict(status="SKIPPED", reason="Graded practice geometry does not establish these literal runs")
    assert wrong == [25, 38] and selection["index"] == decision["selection_index"]
    lane1 = ROOT.with_name("NoitaEyePuzzle")
    proposal_pin, packet_pin = selection["proposal"], decision["packet"]
    assert proposal_pin["path"] == "generated/sealed83_900_1731/workers/en0-v4-start18.json"
    assert packet_pin["path"] == "generated/jointinit83_1728/sealed900/solver/en0.packet.json"
    for spec in (packet_pin, proposal_pin):
        path = lane1 / spec["path"]
        if not path.is_file():
            return dict(status="SKIPPED", reason="Pinned lane-1 archive file unavailable", path=spec["path"])
        actual = pin(path)
        assert all(actual[k] == spec[k] for k in ("bytes", "sha256"))
    proposal = read(lane1 / proposal_pin["path"])["q"]
    packet = read(lane1 / packet_pin["path"])
    assert sorted(proposal) == list(CARDS)
    for w in windows:
        for (i, s), (j, t) in paired_cells(w):
            a, b = packet["crib"][i][s], packet["crib"][j][t]
            assert a is None or b is None or a == b
    a, b = wrong
    # All other slots agreed with the graded truth, so the two wrong labels are swapped.
    features_pair = features(packet["ciphertext"], windows)
    ranks = {}
    for name, inputs in zip(MODELS, features_pair, strict=True):
        scores = predict(models[name], inputs)
        order = np.argsort(-scores, axis=1, kind="stable")
        inverse_order = np.argsort(order, axis=1) + 1
        ranks[name] = [dict(glyph=proposal[given], planted_slot=true, proposed_slot=given,
                            planted_rank=int(inverse_order[proposal[given], true]),
                            proposed_rank=int(inverse_order[proposal[given], given]))
                       for true, given in ((a, b), (b, a))]
    return dict(status="SCORED_REPAIRED_RUNS_REPORT_ONLY", ranks=ranks,
                checked_windows=len(windows), grade=pin(receipt / "GRADE.json"))


def eye_stage():
    clock("stage3_gate_check")
    pilot_result = read(OUT / "PILOT.json")
    if not pilot_result["stage3_authorized"]:
        write(OUT / "STAGE3.json", dict(status="SKIPPED_BY_PREREGISTERED_GATE", eye_prior=False,
                                        archive_opened=False, pilot=pin(OUT / "PILOT.json")))
        clock("stage3_checkpoint", status="skipped")
        return
    start = read(OUT / "START.json")
    deadline = start["awake_anchor"] + start["awake_limit_seconds"]
    eye, branches, _ = replay_eyes()
    priors, coverage, archive = {}, {}, None
    for branch, windows in branches.items():
        check_budget(deadline)
        if branch == "primary":
            model = read(WORK / "standard.models.json")["arrow"]
            calibration = pilot_result["panels"]["standard"]["summary"]
        else:
            label = f"descriptive_{branch}"
            models, seal = train_and_score("standard", windows, label, deadline)
            model = models["arrow"]
            calibration = grade_arm("standard", label, seal)["summary"]
            if branch == "repaired":
                archive = archive_en0(windows, models)
        probabilities = softmax(predict(model, features(eye, windows)[1]), axis=1)
        priors[branch] = [dict(glyph=g, slots=order.tolist(), probabilities=probabilities[g, order].tolist(),
                               reader_probability=float(probabilities[g, NEAR].sum())) for g, order in
                          enumerate(np.argsort(-probabilities, axis=1, kind="stable"))]
        coverage[branch] = calibration
    write(OUT / "EYE_PRIOR.json", dict(practice_coverage=coverage, priors=priors, slot_origin=0,
                                       scope="Practice coverage is measured on the practice key/source law. "
                                             "Eye windows are candidate arrows; their literal premises can conflict."),
          compact=True)
    write(OUT / "STAGE3.json", dict(status="EYE_SCORE_COMPLETE", eye_prior=pin(OUT / "EYE_PRIOR.json"),
                                    archive_en0=archive))
    clock("stage3_checkpoint", status="Eye scoring complete")


if __name__ == "__main__":
    (WORK / "tmp").mkdir(parents=True, exist_ok=True)
    if OUT != START.parent:
        OUT.mkdir(exist_ok=True)
        if not (OUT / "START.json").exists():
            write(OUT / "START.json", dict(read(START), awake_anchor=awake()))
    actions = {"stage0": stage0, "freeze": protocol, "pilot": pilot, "eye": eye_stage,
               "published": lambda: clock("stage1_checkpoint", freeze_revision=published_protocol()),
               "close": lambda: clock("closeout_checkpoint")}
    actions[sys.argv[1]]()
