"""Train, qualify, then read the frozen Noita opening-tree classifiers once."""

import argparse
from collections import defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from statistics import mean
import subprocess

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

from fl1881_clock import OUT, WORK, check, event, load, pin, stage, write
from fl1881_features import FEATURES, PAIRS, TAIL_KEYS, features
from fl1881_sample import (
    BAR, CONTRASTS, L2, LABELS, MIN_SCALE, MODES, PANELS, SCALE, SPLITS, STRATA,
    check_design, exact_source, sample_group, stage_one,
)
from fl1881_sources import describe, editions, roster


def fit(positive, negative):
    original = np.concatenate((positive, negative)) / SCALE
    center = original.mean(axis=0)
    scale = np.maximum(original.std(axis=0), MIN_SCALE)
    x = (original - center) / scale
    y = np.repeat([1, 0], [len(positive), len(negative)])
    assert len(positive) == len(negative)

    def objective(weights):
        bias, coefficients = weights[0], weights[1:]
        z = bias + x @ coefficients
        error = (expit(z) - y) / len(y)
        loss = np.mean(np.logaddexp(0, z) - y * z) + L2 / 2 * (coefficients @ coefficients)
        return loss, np.r_[error.sum(), x.T @ error + L2 * coefficients]

    fitted = minimize(objective, np.zeros(x.shape[1] + 1), method="L-BFGS-B", jac=True,
                      options={"gtol": 1e-9, "ftol": 1e-13, "maxiter": 1000})
    assert fitted.success and np.max(np.abs(fitted.jac)) < 1e-5, fitted.message
    return dict(center=center.tolist(), scale=scale.tolist(), intercept=float(fitted.x[0]),
                coefficients=fitted.x[1:].tolist(), iterations=fitted.nit)


def score(model, rows):
    x = (np.asarray(rows) / SCALE - model["center"]) / model["scale"]
    return x @ model["coefficients"] + model["intercept"]


def confusion(model, positive, negative):
    tp = int(np.count_nonzero(score(model, positive) > 0))
    fp = int(np.count_nonzero(score(model, negative) > 0))
    p, n = len(positive), len(negative)
    tpr, fpr = tp / p, fp / n
    return dict(tp=tp, fn=p - tp, fp=fp, tn=n - fp, hit_rate=tpr, false_alarm_rate=fpr,
                balanced_accuracy=(tpr + 1 - fpr) / 2)


def pick(arrays, split, label, matched=None):
    panel = label if label in ("mixed", "shuffle") else "natural"
    strata = LABELS[matched] if matched else LABELS[label]
    return np.concatenate([arrays[split, s, panel] for s in strata])


def minimum_category(rows):
    """Cap minimum pair depth at two, as defined in the reading rule."""
    return (rows[:, 0] == 36).astype(np.uint8) + (rows[:, 1] == 36)


def placement_support(rows):
    """For a reading, count held-out draws at or above its two tail coordinates."""
    root = minimum_category(rows)
    return [[int(np.count_nonzero((root >= minimum) & (rows[:, 6] >= maximum)))
             for maximum in range(31)] for minimum in range(3)]


def sample_counts(arrays):
    r = np.asarray(arrays)
    a, b, c, d = r[:, 5] == 9, r[:, 1] == 36, r[:, 6] >= 20, r[:, 6] >= 24
    flags = (a, b, c, d, a & c, a & d, b & d)
    return dict(draws=len(r), counts={key: int(np.count_nonzero(flag))
                                      for key, flag in zip(TAIL_KEYS, flags)})


def exact_summary(sources, source_tails, labels, split):
    by_stratum = defaultdict(list)
    for source in sources:
        if source.stratum in labels and split in ("all", source.split):
            by_stratum[source.stratum].append(source_tails[source.name]["exact"])
    assert len(by_stratum) == len(labels)
    probabilities = {}
    for key in TAIL_KEYS:
        by_mode = {mode: mean(mean(r[mode]["window_average"][key] for r in stratum)
                             for stratum in by_stratum.values()) for mode in MODES}
        probabilities[key] = dict(by_mode, effective_mode_mean=mean(by_mode.values()))
    return probabilities


def stage_two():
    with stage(2) as check_stage:
        check_design()
        sources = editions(audit=False)
        inventory = load(OUT / "STAGE1.json")
        assert [describe(s) for s in sources] == inventory["sources"]
        source_tails = {source.name: dict(
            language=source.language, kind=source.kind, split=source.split,
            exact=exact_source(source, check_stage),
        ) for source in sources}
        groups = roster(sources)
        arrays = {}
        for split, stratum in product(SPLITS, STRATA):
            group, source_counts = sample_group(split, stratum, groups[split, stratum], check_stage)
            for panel, values in group.items():
                arrays[split, stratum, panel] = values
            for edition, counts in source_counts.items():
                source_tails[edition]["sample"] = counts
        matrix_pins = []
        for key, matrix in arrays.items():
            target = WORK / ("-".join(key) + ".npy")
            with target.open("xb") as stream:
                np.save(stream, matrix, allow_pickle=False)
            matrix_pins.append(pin(target))

        models = {}
        for positive, negative in CONTRASTS:
            pos_train = pick(arrays, "train", positive)
            neg_train = pick(arrays, "train", negative, positive if negative == "mixed" else None)
            model = fit(pos_train, neg_train)
            pos_test = pick(arrays, "heldout", positive)
            neg_test = pick(arrays, "heldout", negative, positive if negative == "mixed" else None)
            test = confusion(model, pos_test, neg_test)
            identifier = f"{positive}_vs_{negative}"
            models[identifier] = dict(
                positive=positive, negative=negative, model=model,
                training=confusion(model, pos_train, neg_train), heldout=test,
                positive_support=placement_support(pos_test), negative_support=placement_support(neg_test),
                powered=test["balanced_accuracy"] >= BAR,
            )
            if negative == "mixed":
                shuffle = pick(arrays, "heldout", "shuffle", positive)
                models[identifier]["shuffle_diagnostic"] = confusion(model, pos_test, shuffle)

        classes = dict(LABELS, **{s: (s,) for s in STRATA})
        class_tails = {}
        for class_name, strata in classes.items():
            class_tails[class_name] = {}
            for split in ("all", *SPLITS):
                selected = SPLITS if split == "all" else (split,)
                class_tails[class_name][split] = dict(
                    exact=exact_summary(sources, source_tails, strata, split),
                    sample={panel: sample_counts(np.concatenate([
                        arrays[s, label, panel] for s in selected for label in strata
                    ])) for panel in PANELS},
                )

        write(OUT / "TAILS.json", dict(primary="first_and_deep20",
                                      classes=class_tails, sources=source_tails))
        write(OUT / "STAGE2.json", dict(
            regeneration="Single-threaded venv python -B scripts/fl1881_model.py pilot "
                         "(use fresh output and generated directories; preserve DESIGN and STAGE1).",
            matrix_pins=matrix_pins, models=models, accuracy_bar=BAR,
            minimum_heldout_per_class=min(m["heldout"]["tp"] + m["heldout"]["fn"] for m in models.values()),
            powered=[name for name, item in models.items() if item["powered"]],
            eye_scoring_calls=0,
        ))
        write(OUT / "FREEZE.json", dict(
            pinned=[pin(OUT / name) for name in ("DESIGN.json", "STAGE0.json", "STAGE1.json",
                                                "STAGE2.json", "TAILS.json")],
            bar=BAR, models=tuple(models), powered=[name for name, m in models.items() if m["powered"]],
            rule="Use the DESIGN.json reading rule and STAGE2.json locked model parameters.",
        ))


def git(*args):
    return subprocess.check_output(["git", "-c", "pack.threads=1", *args], timeout=50)


def remote_has(revision):
    before = git("ls-remote", "origin", "refs/heads/main").decode().split()[0]
    if before != revision:
        git("fetch", "--no-tags", "origin", "main")
        git("merge-base", "--is-ancestor", revision, "FETCH_HEAD")
    assert git("show", f"{revision}:{OUT}/FREEZE.json") == (OUT / "FREEZE.json").read_bytes()
    return before


def confirm(revision):
    check_design()
    freeze = load(OUT / "FREEZE.json")
    assert all(row == pin(row["path"]) for row in freeze["pinned"])
    return remote_has(revision), freeze


def calculate_reading(item, row):
    model = item["model"]
    decision_score = float(score(model, row))
    positive = decision_score > 0
    test = item["heldout"]
    true_pos_draws, true_neg_draws = test["tp"] + test["fn"], test["tn"] + test["fp"]
    decision_hits = test["tp"] if positive else test["fn"]
    decision_alarms = test["fp"] if positive else test["tn"]
    pos_prob = (decision_hits + 0.5) / (true_pos_draws + 1)
    neg_prob = (decision_alarms + 0.5) / (true_neg_draws + 1)
    lr = pos_prob / neg_prob
    root = int(row[0] == 36) + int(row[1] == 36)
    maximum = row[6]
    supports = tuple(item[f"{label}_support"][root][maximum] for label in ("positive", "negative"))
    return dict(
        positive=item["positive"], negative=item["negative"],
        decision=item["positive"] if positive else item["negative"], score=decision_score,
        heldout_confusion=test, decision_probability_if_positive=pos_prob,
        decision_probability_if_negative=neg_prob, likelihood_ratio_positive_over_negative=lr,
        prior_odds_positive_over_negative=1, nominal_odds_positive_over_negative=lr,
        calibration_tail_counts=dict(positive=supports[0], negative=supports[1]),
        tail_calibrated=all(supports),
        favoured_kind_or_language=(
            item["positive"] if lr > 1 else item["negative"] if lr < 1 else None
        ) if all(supports) and item["negative"] != "mixed" else None,
    )


def stage_three(revision):
    with stage(3):
        upstream, freeze = confirm(revision)
        powered = freeze["powered"]
        if not powered:
            write(OUT / "STAGE3.json", dict(
                eye_scoring_calls=0, reason="No held-out accuracy reached the 0.75 bar.",
                published_freeze=revision, remote_tip_at_check=upstream,
            ))
            return
        models = load(OUT / "STAGE2.json")["models"]
        seal = load(OUT / "STAGE0.json")["geometry_seal"]
        assert all(models[name]["heldout"]["balanced_accuracy"] >= BAR for name in powered)
        write(OUT / "READ_STARTED.json", dict(freeze=revision, powered=powered))
        event("eye_scoring_started", contrasts=powered)
        payload = Path(seal["path"]).read_bytes()
        assert len(payload) == seal["bytes"] and sha256(payload).hexdigest() == seal["sha256"]
        pairs = json.loads(payload)
        assert tuple((a, b) for a, b, _ in pairs) == PAIRS
        row = features(tuple(d for _, _, d in pairs))
        write(OUT / "STAGE3.json", dict(
            status="EXPLORATORY", eye_scoring_calls=1,
            published_freeze=revision, remote_tip_at_check=upstream,
            features=dict(zip(FEATURES, row)), odds_combined=False,
            readings={name: calculate_reading(models[name], row) for name in powered},
        ))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("design")
    subparsers.add_parser("pilot")
    subparsers.add_parser("check")
    reader = subparsers.add_parser("read")
    reader.add_argument("revision")
    args = parser.parse_args()
    if args.command == "design":
        stage_one()
    elif args.command == "pilot":
        stage_two()
    elif args.command == "check":
        check()
        check_design()
    elif args.command == "read":
        stage_three(args.revision)


if __name__ == "__main__":
    main()
