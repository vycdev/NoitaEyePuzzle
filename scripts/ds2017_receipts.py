"""Grade the archived ladder and create its compact handoff."""
from collections import Counter

from ds2017_run import ARMS, OUT, PLANTS, START, WORK, checkpoint
from ft1578_runtime import ROOT, awake, free_disk, pin, read, write

ORDER = ("1", "2", "3", "5", "8", "all")


def rank_minimum(by_depth):
    return min((row["rank"] for row in by_depth.values() if row["status"] == "ranked"), default=None)


def grade():
    stage = read(OUT / "STAGE1.json")
    plan = read(OUT / "STAGE1_PLAN.json")
    prepared = read(WORK / "prepared.json")
    rows = {}
    for k in ORDER:
        sheets = stage["rungs"][k]
        ranks = {case: {arm: rank_minimum(item["ranks"][arm]) for arm in ARMS}
                 for case, item in sheets.items()}
        best = {case: min((value for value in arms.values() if value is not None), default=None)
                for case, arms in ranks.items()}
        eligible = [value for value in best.values() if value is not None]
        truth = [sheets[case]["true"] for case in PLANTS]
        controls = [sheets[case]["wrong"] for case in PLANTS]
        pairs = list(zip(truth, controls, strict=True))
        control_unknown = sum(
            control is None
            or any(call["awake_capped"] for call in control["calls"])
            for control in controls
        )
        wrong_legal = sum(row is not None and row["reencrypting_decks"] > 0 for row in controls)
        exact = sum(row is not None and row["exact_deck"] for row in truth)
        at_most_2000 = sum(rank <= 2000 for rank in eligible)
        rows[k] = dict(
            exact_decks=exact, exact_cpu_s=[row["exact_cpu_s"] if row else None for row in truth],
            selected_swaps=[row["selected_swaps"] if row else None for row in truth],
            branch_rank_by_prior=ranks, best_branch_rank=best, ranks_at_most_2000=at_most_2000,
            rank_to_cover_three=sorted(eligible)[2] if len(eligible) >= 3 else None,
            wrong_prefix_impossible=sum(row is not None and row["status"] == "PREFIX_INFEASIBLE"
                                        for row in controls),
            wrong_legal_decks=wrong_legal, wrong_incomplete=control_unknown,
            wrong_distances=[row["selected_swaps"] if row else None for row in controls],
            wrong_farther=sum(a is not None and b is not None and a["selected_swaps"] is not None
                              and b["selected_swaps"] is not None and b["selected_swaps"] > a["selected_swaps"]
                              for a, b in pairs),
            true_cpu_s=sum(row["cpu_s"] for row in truth if row),
            wrong_cpu_s=sum(row["cpu_s"] for row in controls if row),
            supplied_positive_nodes=[sheets[case]["positive_nodes"] for case in PLANTS],
            supplied_flags=[sheets[case]["fixed_cells"] for case in PLANTS],
            g1=(at_most_2000 >= 3 and exact >= 3 and wrong_legal == 0 and control_unknown == 0),
        )
    support_defects = {}
    for case, data in prepared.items():
        support_defects[case] = {}
        for k, (flags, _) in data["flags"].items():
            support_defects[case][k] = dict(
                leading_spaces=[i for i, row in enumerate(flags) if row[0] == 1],
                consecutive_spaces=[(i, t) for i, row in enumerate(flags)
                                    for t, (a, b) in enumerate(zip(row, row[1:])) if a == b == 1],
            )
    smallest = next((k for k in ORDER if rows[k]["exact_decks"] >= 3), None)
    price_rung = smallest or "all"
    complete_branch_times = [row["cpu_s"] for sheet in stage["rungs"][price_rung].values()
                             if (row := sheet["true"]) and
                             not any(call["awake_capped"] for call in row["calls"])]
    if not complete_branch_times:
        raise ValueError("The pricing rung has no completed true branches")
    per_branch = sum(complete_branch_times) / len(complete_branch_times)
    capacity = int(48 * 3600 / per_branch)
    passed = any(rung["g1"] for rung in rows.values())
    assert not passed, "Stage 2 needs a pre-draw freeze before running."
    price = dict(rung=price_rung, measured_mean_cpu_s=per_branch, samples=len(complete_branch_times),
                 branches_in_48h_one_cpu=capacity, branches_in_48h_two_cpu=2 * capacity,
                 three_sheet_portfolio_cpu_s=None if rows[price_rung]["rank_to_cover_three"] is None else
                 per_branch * rows[price_rung]["rank_to_cover_three"],
                 no_finite_three_sheet_price=rows[price_rung]["rank_to_cover_three"] is None)
    report = dict(status="G1_FAIL", order=PLANTS, smallest_three_exact_rung=smallest, rows=rows,
                  price=price, stage2="GATED", stage3="GATED", matched_fresh_controls="GATED",
                  support_defects=support_defects, total_native_cpu_s=stage["total_native_cpu_s"])
    write(OUT / "GATES.json", report)
    tallies = Counter(row["status"] for k in ORDER for sheet in stage["rungs"][k].values()
                      for label in ("true", "wrong") if (row := sheet[label]))
    write(OUT / "TRACKED_ROW.json", dict(
        step=2017, solver="wb2008-v1 initialization with seeded md2014 search and exact polish",
        model="Separator16", known_letters=0, supplied=["16-card space move", "true prefix decisions on each pilot rung"],
        withheld=["initial deck", "space times outside the supplied clock cut", "reader-bank sites and letter names"],
        target_configuration="Move supplied, deck and space times withheld, first k shared space events guessed.",
        supplied_pilot_k=[1, 2, 3, 5, 8, "all pre-window"], guessed_portfolio="Gated by the ranked-branch and exact-deck pilot.",
        budget=dict(true_cpu_s_per_sheet_per_rung=300, wrong_survivor_cpu_s_per_sheet_per_rung=plan["surviving_wrong_cap_cpu_s"],
                    workers=2, total_native_cpu_s=stage["total_native_cpu_s"]),
        result=dict(smallest_three_exact_rung=smallest,
                    exact_per_rung={k: rows[k]["exact_decks"] for k in ORDER},
                    qualifying_ranks_per_rung={k: rows[k]["ranks_at_most_2000"] for k in ORDER},
                    wrong_prefix_impossible=tallies["PREFIX_INFEASIBLE"], g1="FAIL", g2="GATED",
                    full_panel="GATED", eye_access=False, readable_search_output=False),
        evidence="results/deckseed_2017_20261128/GATES.json",
    ))
    return report


def retention():
    files = [WORK / "ds2017-window", WORK / "ds2017-toy", WORK / "prepared.json"]
    stage = read(OUT / "STAGE1.json")
    witnesses = [row["witness"] for rung in stage["rungs"].values() for sheet in rung.values()
                 for label in ("true", "wrong") if (row := sheet[label])]
    files.extend(ROOT / item["path"] for item in witnesses)
    paths = [pin(path) for path in files]
    write(OUT / "RETAINED.json", dict(total_bytes=sum(p["bytes"] for p in paths), files=paths))
    return len(paths)


if __name__ == "__main__":
    deadline = START["start_awake"] + START["hard_awake_seconds"]
    if awake() >= deadline:
        raise TimeoutError("3.5-hour awake cap")
    checkpoint("CLOSEOUT_START", status="RUNNING", deadline_awake=deadline, free_bytes=free_disk())
    report = grade()
    files = retention()
    print(report["status"], report["smallest_three_exact_rung"], report["price"], files)
