"""Physical replay of the failed primary forecasts and the transfer-only atlas ties."""

import json
from collections import Counter
from itertools import combinations
from statistics import median

import replay
import run
import screen


def direct_chart(a, b):
    chart, reverse = {}, {}
    for source, target in zip(a, b):
        if source in chart and chart[source] != target:
            return None
        if target in reverse and reverse[target] != source:
            return None
        chart[source] = target
        reverse[target] = source
    return chart


def primary_failure_cells(body, physical, mask):
    informative = []
    train_sizes, forecasts = Counter(), Counter()
    for reference, r in enumerate(body[:6]):
        for start in range(28, 66):
            left = r[start:start + 30]
            for panel, p in enumerate(body):
                if panel == reference:
                    continue
                for target in range(start - 3, start + 4):
                    right = p[target:target + 30]
                    chart = direct_chart(left[:20], right[:20])
                    if chart is None:
                        continue
                    train_sizes[len(chart)] += 1
                    available = [i for i in range(20, 30) if left[i] in chart]
                    forecasts[len(available)] += 1
                    assert not (mask[reference].isdisjoint(range(start + 20, start + 30)) and
                                mask[panel].isdisjoint(range(target + 20, target + 30)))
                    if len(available) < 5:
                        continue
                    informative.append({
                        "reference": screen.PANELS[reference], "start": start,
                        "target": screen.PANELS[panel], "target_start": target,
                        "body_offsets_forecast_expected_observed": [[i, chart[left[i]], right[i]] for i in available],
                        "forecast_site_pupils": [[physical[reference][start + i][2], physical[panel][target + i][2]]
                                                 for i in available],
                        "training_chart": sorted(chart.items()),
                        "complete_chart_exists": direct_chart(left, right) is not None,
                    })
    return informative, sorted(train_sizes.items()), sorted(forecasts.items())


def atlas_ties(body, records, stored_classes):
    matches = []
    for group in stored_classes:
        for x, y in combinations(group, 2):
            left, start, n, clear_x = x
            right, target, k, clear_y = y
            if left == right:
                continue
            assert n == k and not clear_x and not clear_y
            assert left >= 6 and right >= 6
            key = screen.PANELS[left], screen.PANELS[right]
            covering = []
            for name, panels, ((lo, hi), (a, b)) in records:
                if panels == key and lo <= start and start + 30 <= hi and target - start == a - lo:
                    assert a <= target and target + 30 <= b
                    covering.append(name)
            result = replay.chart_witness(body, (left, start, right, target), minimum=0)
            assert result["forecasts"] == [(i, body[left][start + i], body[right][target + i]) for i in range(20, 30)
                                            if body[left][start + i] in body[left][start:start + 20]]
            matches.append({"panels": key, "starts": [start, target], "forecast_count": n,
                            "atlas_covering_alignments": covering})
    return matches


def main():
    start = run.tick()
    body, physical = run.read_eyes()
    mask, atlas = run.read_atlas(body)
    primary = json.loads((run.RESULTS / "primary.json").read_bytes())["eye"]
    followup = json.loads((run.RESULTS / "all_starts.json").read_bytes())
    legs, sizes, forecasts = primary_failure_cells(body, physical, mask)
    assert sum(count for _, count in sizes) == primary["unmasked"]["stages"]["trained"]
    assert sum(count for _, count in forecasts) == sum(count for _, count in sizes)
    assert len(legs) == primary["unmasked"]["stages"]["forecast_eligible"]
    assert sum(all(a == b for _, a, b in leg["body_offsets_forecast_expected_observed"])
               for leg in legs) == primary["unmasked"]["stages"].get("forecasts_pass", 0)
    joins = atlas_ties(body, atlas, followup["eye_cross_panel_classes"])
    nulls = json.loads((run.RESULTS / "null_draws.json").read_bytes())
    stages = {}
    for name, draws in nulls.items():
        stages[name] = {}
        for view in ("unmasked", "masked"):
            stage = {}
            for k in ("trained", "forecast_eligible", "forecasts_pass", "exact", "exact_below_forecast_minimum"):
                vals = [draw[view]["stages"].get(k, 0) for draw in draws]
                stage[k] = min(vals), median(vals), max(vals)
            stages[name][view] = stage
    run.save("diagnostic_replay.json", {"runtime": run.elapsed(start), "forecast_eligible_primary_legs": legs,
                                       "primary_training_distinct_count_histogram": sizes,
                                       "primary_forecast_opportunity_histogram": forecasts,
                                       "null_stage_min_median_max": stages, "all_starts_transfer_ties": joins})
    print({"unique_primary_forecast_eligible_legs": len(legs), "transfer_pairs": len(joins),
           "transfer_pairs_fully_inside_atlas_alignments": sum(bool(row["atlas_covering_alignments"]) for row in joins)},
          flush=True)


if __name__ == "__main__":
    main()
