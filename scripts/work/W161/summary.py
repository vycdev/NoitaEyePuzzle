"""Reconcile the replication, exact edit census and chart-tolerance receipts."""

from collections import Counter, defaultdict
from fractions import Fraction

from design import ARMS, RESULTS, SOURCE_WIDTH, TYPES, load, save, utc


def total_rows(rows):
    total = Counter()
    for row in rows:
        total.update(row)
    return total


def strings_of_rates(rows):
    out = {}
    for condition in ("assigned", "uniform"):
        out[condition] = {}
        for stage in ("AB", "C16", "C24"):
            out[condition][stage] = {}
            for kind in TYPES:
                total = sum((Fraction(*row["rates"][kind][stage][condition]) for row in rows),
                            Fraction())
                mean = total / len(rows)
                out[condition][stage][kind] = {
                    "fraction": [mean.numerator, mean.denominator], "percent": round(100 * float(mean), 4)}
    return out


def evaluate(these, base="AB"):
    final = these["C24"]
    n = final["none"]["assigned"]
    gain = sum(final[arm]["correct"] - these[base][arm]["correct"] for arm in TYPES)
    meets = gain >= n // 4 and all(final[k]["correct"] >= 3 * n // 4 for k in TYPES)
    meets &= all(final[k]["wrong_one_edit"] <= n // 16 for k in ARMS[3:])
    return meets, gain


def main():
    replication = [load(RESULTS / f"replication_{block}_grade.json") for block in range(1, 5)]
    primary = load(RESULTS / "grades.json")
    census = [load(RESULTS / f"census_{block}.json") for block in range(5)]
    tolerant = load(RESULTS / "tolerant_chart.json")

    intervals = set()
    for receipt, key in [(primary, "source_location"), *((rep, "location") for rep in replication)]:
        locations = {tuple(case[key]) for case in receipt["cases"].values()}
        assert len(locations) == 32 and not (locations & intervals)
        intervals |= locations
    order = sorted(intervals)
    assert len(order) == 160
    assert all(x[:2] != y[:2] or x[2] + SOURCE_WIDTH <= y[2] for x, y in zip(order, order[1:]))
    census_locations = {(lang, rune, offset) for receipt in census for case in receipt["cases"]
                        for lang, _, rune, offset in [case["tract"]]}
    assert census_locations == intervals

    aggregate = {}
    for oracle in ("known", "unknown"):
        pooled = {
            stage: {arm: total_rows([block[oracle][stage][arm] for block in replication])
                    for arm in ARMS}
            for stage in replication[0][oracle]
        }
        passes, gain = evaluate(pooled)
        block_passes = sum(block[f"{oracle}_rule"]["passes"] for block in replication)
        aggregate[oracle] = {
            "tallies": pooled, "pooled_rate_thresholds_pass": passes, "net_new_correct": gain,
            "blocks_passing": block_passes, "replication_rule_pass": passes and block_passes >= 3,
        }

    cohorts = defaultdict(list)
    for block, labelled in enumerate(census):
        for case in labelled["cases"]:
            lang, density = case["tract"][:2]
            cohorts[f"block_{block}"].append(case)
            cohorts[lang].append(case)
            cohorts[density].append(case)
            cohorts[f"{lang}_{density}"].append(case)
            cohorts["all_tracts"].append(case)
            if block:
                cohorts["replication_tracts"].append(case)
    rates = {name: {"tracts": len(rows), "rates": strings_of_rates(rows)} for name, rows in cohorts.items()}
    tolerant_scores = {}
    for block, labels in tolerant["tallies"].items():
        tolerant_scores[block] = {}
        for law, arms in labels.items():
            trial = {"C24": {k: v | {"assigned": v["packets"]} for k, v in arms.items()},
                     "AB": {k: {"correct": v["baseline_AB_correct"]} for k, v in arms.items()}}
            meets, gain = evaluate(trial)
            tolerant_scores[block][law] = {"thresholds_pass": meets, "gain_over_AB": gain}
    for law in tolerant["tallies"]["0"]:
        pooled = {arm: total_rows([tolerant["tallies"][str(block)][law][arm]
                                  for block in range(1, 5)]) for arm in ARMS}
        trial = {"C24": {k: v | {"assigned": v["packets"]} for k, v in pooled.items()},
                 "AB": {k: {"correct": v["baseline_AB_correct"]} for k, v in pooled.items()}}
        meets, gain = evaluate(trial)
        block_passes = sum(tolerant_scores[str(block)][law]["thresholds_pass"] for block in range(1, 5))
        tolerant_scores.setdefault("replication_pooled", {})[law] = {
            "thresholds_pass": meets, "gain_over_AB": gain, "passing_blocks": block_passes,
            "replication_rule_pass": meets and block_passes >= 3, "tallies": pooled}
    out = {
        "nonoverlapping_intervals": len(intervals), "replication": aggregate,
        "replication_audits": total_rows([block["audits"] for block in replication]),
        "census": rates, "census_audits": total_rows([block["audits"] for block in census]),
        "tolerant_chart_thresholds": tolerant_scores, "verified_utc": utc(),
    }
    save(RESULTS / "summary.json", out)
    print({"replication": aggregate, "census_total": rates["all_tracts"],
           "census_audits": out["census_audits"], "tolerant": tolerant_scores})


if __name__ == "__main__":
    main()
