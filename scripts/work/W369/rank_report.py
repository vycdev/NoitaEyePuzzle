"""Shared packet-level rank calibration for the two fixed diagnostic menus."""

import json
from pathlib import Path
import sys

from primary_report import read_table, wilson


EQUAL_METRICS = ("forward", "in_fiber", "longest", "abundance")
COUNT_METRICS = ("full", "counts", "remainder")
ARMS = ("mixture", "fixed", "equal weight")


def robust_rank(metric, row):
    if metric in ("in_fiber", "longest", "abundance"):
        value = -int(row["parent_" + metric + "_rank"])
    else:
        value = float(row[metric])
    return value, int(row["tie_" + metric])


def compare(rows, cutoffs, metrics):
    calls = {}
    keep = {}
    for metric in metrics:
        keep[metric] = [robust_rank(metric, row) > cutoffs[metric] for row in rows]
        hits = sum(keep[metric])
        calls[metric] = {"calls": hits, "rate": hits / len(rows), "interval": wilson(hits, len(rows))}
    reference = keep[metrics[0]]
    comparisons = {}
    for metric in metrics[1:]:
        comparisons[metric] = {
            "reference_only": sum(a and not b for a, b in zip(reference, keep[metric])),
            "comparison_only": sum(b and not a for a, b in zip(reference, keep[metric])),
        }
    return {"n": len(rows), "rates": calls, "paired_to_first": comparisons}


def main():
    protocol, scores_path, output_path = sys.argv[1:]
    metrics = {"equal": EQUAL_METRICS, "counts": COUNT_METRICS}[protocol]
    rows = read_table(scores_path)
    assert len(rows) == 2560
    calibration = [row for row in rows if (row["arm"], row["phase"]) == ("1", "0")]
    assert len(calibration) == 1024
    thresholds = {metric: sorted(robust_rank(metric, row) for row in calibration)[973] for metric in metrics}
    assert all(sum(robust_rank(metric, row) > thresholds[metric] for row in calibration) == 50 for metric in metrics)
    heldout = {}
    for arm, name in enumerate(ARMS):
        heldout[name] = [row for row in rows if (row["arm"], row["phase"]) == (str(arm), "1")]
        assert len(heldout[name]) == 512
    summaries = {name: compare(data, thresholds, metrics) for name, data in heldout.items()}
    for component, name in enumerate(("slow", "fast")):
        subset = [row for row in heldout["mixture"] if row["component"] == str(component)]
        summaries[name] = compare(subset, thresholds, metrics)
    output = {"nominal_probability": 51 / 1025, "cutoffs": thresholds, "heldout": summaries}
    if protocol == "equal":
        output["pseudo_calls"] = {
            metric: sum(int(row["pseudo_" + metric + "_rank"]) <= 10 for row in heldout["fixed"])
            for metric in metrics[1:]
        }
        output["longest_exact_ties_all_refs"] = {
            name: sum(int(row["parent_longest_equal"]) == 199 for row in data)
            for name, data in heldout.items()
        }
        output["abundance_exact_ties_all_refs"] = {
            name: sum(int(row["parent_abundance_equal"]) == 199 for row in data)
            for name, data in heldout.items()
        }
    Path(output_path).write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    main()
