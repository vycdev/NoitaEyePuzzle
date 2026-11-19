"""Grade already sealed decisions and measure how close alternate layouts came."""
from hashlib import sha256

import numpy as np

from ps1472_pool import counts_by_accuracy
from ps1472_selector import features
from ro1475_pipeline import C2_FREEZE, select
from ro1475_runtime import read

TOTAL = 1027
MINIMUM = 1007


def annotate(pool, decision, truth):
    if decision is None:
        return None
    i = next(i for i, row in enumerate(pool.records) if row["text_sha256"] == decision["text_sha256"])
    if truth is None:
        return dict(decision, correct=None, reencrypted_messages=9)
    diffs = np.flatnonzero(pool.texts[i] != truth).tolist()
    return dict(decision, correct=TOTAL-len(diffs), residual_positions=diffs,
                equivalence_certified=True, reencrypted_messages=9)


def summarize(pool, decisions, truth):
    counts = None if truth is None else counts_by_accuracy(pool, truth)
    return dict(certificates=len(pool.records),
                best_correct=int(counts.max()) if counts is not None and len(counts) else None,
                qualifying=int(np.count_nonzero(counts >= MINIMUM)) if counts is not None else None,
                C2=annotate(pool, decisions["C2"], truth),
                C1=annotate(pool, decisions["C1"], truth), C1_route=decisions["C1_route"],
                C2_leader=annotate(pool, decisions["C2_leader"], truth))


def wrong_layout_proximity(pool, wrong, truth):
    membership = [bool(set(row["layouts"]) & wrong) for row in pool.records]
    if not any(membership):
        return None
    config = read(C2_FREEZE)
    rank4 = np.argsort(-pool.old4, kind="stable")
    rank5 = np.argsort(-pool.s5, kind="stable")
    i4 = next(rank for rank, i in enumerate(rank4, 1) if membership[i])
    i5 = next(rank for rank, i in enumerate(rank5, 1) if membership[i])
    top = int(rank4[i4-1])
    solo = pool.subset(np.arange(len(pool.records)) == top)
    solo_info = features(solo.texts, solo.old4, solo.message4)[config["method"]][1]
    actual_info = dict(solo_info, envelope=float(min(pool.message4[top] - pool.message4.max(axis=0))),
                       gap=float(pool.old4[top] - pool.old4[rank4[1 if i4 == 1 and len(rank4) > 1 else 0]]))
    return dict(
        best_order_four_rank=i4, best_order_five_rank=i5,
        order_four_lag=float(pool.old4[rank4[0]] - pool.old4[top]),
        order_five_lag=float(pool.s5[rank5[0]] - pool.s5[rank5[i5-1]]),
        best_order_four=annotate(pool, dict(pool.records[top], features=actual_info), truth),
        C2_deficits=[{name: cutoff - actual_info[name] for name, cutoff in clause["minimums"]
                      if actual_info[name] < cutoff}
                     for clause in config["clauses"] if (len(pool.records) == 1) == clause["singleton"]],
    )


def grade_case(result, pools, combined, text=None, true_layout=None, truth_removed=False):
    truth = np.frombuffer(text, dtype=np.uint8) if text is not None else None
    blind = result["decisions"]
    summary = summarize(combined, blind["union"], truth)
    per_layout = {name: summarize(pool, blind["per_layout"][name], truth)
                  for name, pool in pools.items()}
    counterfactual = per_layout.get(true_layout)
    wrong = set(pools) - {true_layout}
    safety = [method for method in ("C2", "C1")
              if (picked := summary[method]) is not None and truth is not None
              and picked["correct"] < MINIMUM and set(picked["layouts"]) & wrong]
    state = dict(survivors=result["refutation"]["survivors"], omissions=result["omitted"],
                 true_layout=true_layout, union=summary, per_layout=per_layout,
                 supplied_layout=counterfactual, wrong_layout_safety_failure=safety,
                 wrong_layout_proximity=wrong_layout_proximity(combined, wrong, truth) if text is not None else None,
                 truth_sha256=sha256(text).hexdigest() if text is not None else None)
    if truth_removed:
        keep = counts_by_accuracy(combined, truth) < MINIMUM
        control = combined.subset(keep)
        state["truth_removed"] = dict(remaining=len(control.records), removed=len(combined.records)-len(control.records),
                                      **summarize(control, select(control), truth))
    return state
