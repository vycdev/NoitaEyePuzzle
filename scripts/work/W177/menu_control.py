"""Replay the selector with random admission menus matched in size by width."""

import argparse
import random
from collections import Counter, defaultdict

import boundary_screen as sc
from scripts.work.W154.replay import coordinate_graph, graph_summary, within
from audit import mask_contains

SEED = 202612031790000
COUNT = 399
OUTPUT = sc.RESULTS / "matched_menus.json"
FORCED_OUTPUT = sc.RESULTS / "matched_menus_with_inclusion.json"


def evaluate(forced=False):
    literal_geometry = {window for window in sc.GEOMETRIES if mask_contains(window, "hinted")}
    by_width = defaultdict(list)
    for window in sc.GEOMETRIES:
        by_width[window[2]].append(window)
    histogram = Counter(window[2] for window in literal_geometry)
    selection = sc.read(sc.SEALED)
    evaluation = sc.read(sc.RESULTS / "evaluation.json")
    assert selection["protocol"] == sc.protocol_pin()
    truths = sc.read(sc.TRUTH)["packets"]
    indexed = []
    for packet, report, truth in zip(sc.read(sc.PUBLIC), selection["packets"], truths):
        assert packet["id"] == report["id"] == truth["id"]
        options = [sorted(((a, b, tuple(window), idx) for a, b, window, idx in lane),
                          key=lambda opt: (-opt[0], -opt[1], opt[2][2], opt[2], opt[3]))
                   for lane in report["options"]]
        indexed.append((packet["rows"], options, truth))
    assert len(indexed) == len(truths)
    truths_by_seed = {truth["seed"]: tuple(map(tuple, truth["tracts"]))
                      for _, _, truth in indexed}
    caches = [{} for _ in indexed]
    closure_checks = 0

    def tally(menu_for):
        nonlocal closure_checks
        result = Counter()
        for (rows, options, truth), cache in zip(indexed, caches):
            arm = truth["arm"]
            menu = menu_for(truth["seed"])
            by_leg = tuple(next((option[2] for option in lane if option[2] in menu), None)
                           for lane in options)
            both = all(by_leg)
            if by_leg not in cache:
                summary = sc.prior.score_windows(rows, by_leg, sc.PERIODS)
                cache[by_leg] = []
                for i, tuple_setting in enumerate(sc.PERIODS):
                    edges, _ = coordinate_graph(rows, tuple_setting, by_leg, truth["chart"])
                    graph_outcome = graph_summary(edges)
                    primary = summary[i][2]
                    assert graph_outcome["classes"] == primary["classes"]
                    assert graph_outcome["colliding_labels"] == [list(pair) for pair in primary["colliding_labels"]]
                    assert graph_outcome["rejected"] == primary["rejected"]
                    if not graph_outcome["rejected"]:
                        cache[by_leg].append(i)
                    closure_checks += 1
            if arm == "two":
                result["actual_tracts_admitted"] += sum(tuple(tract) in menu for tract in truth["tracts"])
                result["true_tract_pair_admitted"] += all(tuple(tract) in menu for tract in truth["tracts"])
                both_correct = both and all(within(window, tract) for window, tract in zip(by_leg, truth["tracts"]))
                result["dual_contained"] += both_correct
                result["correct_dual_unique_true"] += both_correct and cache[by_leg] == [truth["tuple_index"]]
            else:
                result[f"{arm}_false_duals"] += both
                result[f"{arm}_false_valid_duals"] += both and bool(cache[by_leg])
        return result

    observed = tally(lambda _: literal_geometry)
    assert observed["correct_dual_unique_true"] == evaluation["boards"]["hinted"]["two"]["correct_dual_unique_true"]
    assert observed["one_false_duals"] == evaluation["boards"]["hinted"]["one"]["false_dual"]
    assert observed["renamed_false_duals"] == evaluation["boards"]["hinted"]["renamed"]["false_dual"]
    results = []
    conditioned_pools = {
        seed: {width: [window for window in windows if window not in known]
               for width, windows in by_width.items()}
        for seed, known in truths_by_seed.items()
    }

    def sample_menu(rng, by_width, required):
        used = Counter(window[2] for window in required)
        sampled = set(required)
        for width in sorted(by_width):
            sampled.update(rng.sample(by_width[width], histogram[width] - used[width]))
        assert len(sampled) == len(literal_geometry)
        return sampled

    for sample in range(COUNT):
        seed = SEED + sample
        if forced:
            menus = {}
            for matched_seed, known in truths_by_seed.items():
                rng = random.Random(202612031810000 + 1536 * sample + matched_seed - sc.SEED_BASE)
                menus[matched_seed] = sample_menu(rng, conditioned_pools[matched_seed], set(known))
            results.append({"sham": sample, **tally(menus.__getitem__)})
        else:
            sampled = sample_menu(random.Random(seed), by_width, ())
            results.append({"seed": seed, **tally(lambda _: sampled)})
    tail = sum(x["correct_dual_unique_true"] >= observed["correct_dual_unique_true"] for x in results)
    fields = ("correct_dual_unique_true", "one_false_duals", "renamed_false_duals", "actual_tracts_admitted")
    summary = {"observed": observed, "menu_size": len(literal_geometry), "width_counts": histogram,
               "independently_replayed_union_checks": closure_checks,
               "masks_meeting_observed": tail, "inclusive_tail": [1 + tail, 1 + COUNT],
               "ranges": {f: [min(x[f] for x in results), max(x[f] for x in results)] for f in fields}}
    sc.write(FORCED_OUTPUT if forced else OUTPUT,
             {"selection_pin": sc.digest(sc.SEALED), **summary, "masks": results})
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force-inclusion", action="store_true")
    args = parser.parse_args()
    stage = "matched_menu_forced" if args.force_inclusion else "matched_menu"
    sc.run_stage(stage, lambda: evaluate(args.force_inclusion))
