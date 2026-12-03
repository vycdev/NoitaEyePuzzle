"""Diagnose held-out coverage using the chart, rank and full-key oracles."""

from collections import Counter
import json
from time import process_time

from audit import load_sealed
from followup_review import open_omitted
from reveal import compare, planted_key
from screen import budget_for, project
from settings import ORDER, RESULTS, chart_rows, write_json
from solver import Orthomorphism, SearchLimit, alternate_trail, forecast, make_partial, relaxed_states
from verify import AuditLimit, independent_alternative, local_path_domains, replay_physical, sealed_audit

CPU_LIMIT = 120
RANK_SUPPLIED_LIMITS = (.5, 0, 40_000, 50_000)


def rank_supplied(chart, windows, ranks, deadline):
    rows = chart_rows(windows, chart)
    partial = make_partial(rows, ranks, ORDER)
    table = Orthomorphism(ORDER, partial)
    key = table.complete(budget_for(deadline, (.5, 0, 100000, 0)))
    assert key is not None
    guessed = forecast(chart, windows, (ranks, key))
    allowed = []
    baseline = []
    for window_index, (window, outputs) in enumerate(zip(windows, guessed)):
        following = window["names"][len(window["glyphs"]) - 1:]
        reset = chart[window["glyphs"][-1]]
        known = reset
        okay = True
        formal, simple = [], []
        for i, (name, glyph) in enumerate(zip(following, outputs)):
            if okay:
                d = (ranks[name] - known) % ORDER
                okay = d in partial
                if okay:
                    known = (known + partial[d]) % ORDER
                    assert known == chart[glyph]
            simple.append(glyph if okay else None)
            target = chart[glyph]
            path = following[:i + 1]
            reachable = relaxed_states(table, reset, path, ranks, 0)[-1]
            if reachable == 1 << target:
                formal.append(("unanimous", glyph))
                continue
            try:
                search = alternate_trail(table, reset, path, target, ranks, 0,
                                         budget_for(deadline, RANK_SUPPLIED_LIMITS))
            except SearchLimit:
                formal.append(("UNKNOWN", None))
            else:
                if search is None:
                    formal.append(("unanimous", glyph))
                else:
                    other = forecast(chart, windows, search)
                    assert other[window_index][i] != glyph
                    formal.append(("multiple", None))
        allowed.append(formal)
        baseline.append(simple)
    return partial, allowed, baseline


def independent_rank_audit(chart, windows, ranks, partial, allowed, deadline):
    counts = Counter()
    for window, statuses in zip(windows, allowed):
        names = window["names"][len(window["glyphs"]) - 1:]
        initial = chart[window["glyphs"][-1]]
        for i, (status, glyph) in enumerate(statuses):
            if status != "unanimous":
                continue
            if process_time() >= deadline:
                counts["independent_unknown"] += 1
                continue
            values = local_path_domains(partial, ORDER, initial, names[:i + 1], ranks)
            if values == {chart[glyph]}:
                counts["independent_unanimity"] += 1
                continue
            try:
                alternate = independent_alternative(
                    ORDER, partial, initial, names[:i + 1], ranks, chart[glyph],
                    min(deadline, process_time() + .5),
                )
            except AuditLimit:
                counts["independent_unknown"] += 1
            else:
                assert not alternate
                counts["independent_unanimity"] += 1
    return counts


def evaluate(cohort, case, packet, sealed, deadline):
    chart = case["chart"]
    ranks = ({int(b): rank for b, rank in case["ranks"].items()} if cohort == "main" else dict(case["ranks"]))
    dose = 28 if cohort == "main" else case["dose"]
    windows = packet["windows"]
    truth = [w["glyphs"][dose + 1:dose + 9] for w in case["windows"]]
    i = sealed["menu"].index(case["fault"])
    selected = sealed["joined"][i]
    assert selected["status"] == "SAT"
    if "projection" not in selected:
        projected = project(windows, chart, selected, deadline)
        newly_checked = sealed_audit(
            {"packets": {"oracle": {"chart": chart, "windows": windows}}},
            {"packets": {"oracle": {"menu": [[]], "joined": [{**selected, "projection": projected}]}}}, deadline,
        )
    else:
        projected = selected["projection"]
        newly_checked = {}
    chart_only = projected["cells"]
    partial, oracle, direct = rank_supplied(chart, windows, ranks, deadline)
    independent = independent_rank_audit(chart, windows, ranks, partial, oracle, deadline)
    base_parameters = case["windows"][0]["key"] if cohort == "main" else case["base_parameters"]
    planted = planted_key(base_parameters)
    identity = {"ranks": sorted(ranks.items()), "key": bytes(planted).hex()}
    full_forecasts = replay_physical(chart, windows, identity, suffix=True)
    assert full_forecasts == truth
    for old_window, new_window, baseline in zip(chart_only, oracle, direct):
        for (weak, weak_glyph), (strong, strong_glyph), simple in zip(old_window, new_window, baseline):
            if weak == "unanimous":
                assert (strong == "unanimous" and strong_glyph == weak_glyph) or strong == "UNKNOWN"
            if simple is not None:
                assert (strong, strong_glyph) == ("unanimous", simple)
    chart_result = compare([[glyph for _, glyph in w] for w in chart_only], truth)
    rank_result = compare([[glyph for _, glyph in w] for w in oracle], truth)
    baseline_result = compare(direct, truth)
    assert not (chart_result["wrong"] or rank_result["wrong"] or baseline_result["wrong"])
    return {
        "cohort": cohort, "dose": dose, "language": case["language"], "case": case["case"],
        "chart_only": chart_result, "chart_and_ranks": rank_result, "direct_lookup": baseline_result,
        "all_supplied": compare(full_forecasts, truth), "covered_differences": len(partial),
        "chart_only_statuses": dict(Counter(status for w in chart_only for status, _ in w)),
        "chart_and_rank_statuses": dict(Counter(status for w in oracle for status, _ in w)),
        "rank_audit": dict(independent), "charts_new_audit": newly_checked,
    }


def comparisons(cases):
    groups = {}
    for cohort, dose in (("main", 28), ("depth", 28), ("depth", 36)):
        selected = [r for r in cases if r["cohort"] == cohort and r["dose"] == dose]
        assert len(selected) == 16
        totals = {name: sum(row[name]["correct"] for row in selected)
                  for name in ("chart_only", "chart_and_ranks", "direct_lookup", "all_supplied")}
        caps = {name: sum(row[name].get("UNKNOWN", 0) for row in selected)
                for name in ("chart_only_statuses", "chart_and_rank_statuses")}
        chart_count = totals["chart_only"]
        rank_count = totals["chart_and_ranks"]
        supplied = totals["all_supplied"]
        rank_max = rank_count + caps["chart_and_rank_statuses"]
        total_checks = sum(row["rank_audit"].get("independent_unanimity", 0) for row in selected)
        totals.update(extra_exact_from_completions=rank_count - totals["direct_lookup"], caps=caps,
                      known_rank_unanimous_audited=total_checks,
                      key_gain_at_least_double_rank_gain=(
                          supplied - rank_max >= 2 * (rank_max - chart_count)
                          and total_checks == rank_count
                      ))
        groups[f"{cohort}/{dose}"] = totals
    return groups


def main():
    start = process_time()
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("main_seal")
    parser.add_argument("depth_seal")
    args = parser.parse_args()
    cases, commitments = [], {}
    for cohort, checksum in (("main", args.main_seal), ("depth", args.depth_seal)):
        public, seal = load_sealed(cohort, checksum)
        omitted, _ = open_omitted(public, cohort)
        commitments[cohort] = checksum
        for label, case in omitted["cases"].items():
            if cohort == "main" and case["arm"] != "shared" or cohort == "depth" and case["dose"] not in (28, 36):
                continue
            cases.append(evaluate(cohort, case, public["packets"][label], seal["packets"][label], start + CPU_LIMIT))
    grouped = comparisons(cases)
    result = {"commitments": commitments, "cases": cases, "groups": grouped,
              "cpu_seconds": process_time() - start}
    write_json(RESULTS / "oracles_receipt.json", result)
    print(json.dumps(grouped, indent=2))


if __name__ == "__main__":
    main()
