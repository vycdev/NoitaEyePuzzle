"""Incrementally transfer a working constructive repair toward six deletions."""

import json
import resource
from time import process_time

from column_repair import exact_control, eye_menu
from repair_witness import remap_witness
from screen import RESULTS, save
from split_start import BudgetReached, checkpoint
from tagged_decks import decide_tagged, verify_physical
from witness_merges import controls as transfer_controls


def cell_shifts(words, witness):
    shifts = dict(witness["action_scalars"])
    return {(p, t): shifts[a] for p, word in enumerate(words) for t, a in enumerate(word, 1)}


def uniform(menu, cols, physical):
    return {col for col in cols if all(cell in physical for cell in menu.columns[col])
            and len({physical[cell] for cell in menu.columns[col]}) == 1}


def run():
    control_receipt = {"columns": [exact_control(False), exact_control(True)],
                       "transfer": transfer_controls()}
    start = process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (110, 110))
    deadline = start + 101
    name = "constructive_100_2"
    menu, rebuild, rows, keys = eye_menu(name)
    alphabet = tuple(sorted(set().union(*menu.rows)))
    previous = json.loads((RESULTS / "constructive_retention.json").read_text())
    target = set(previous["retained"])
    prior = previous["selected"]
    prior_kept = menu.removable - set(prior["deletions"])
    prior_words, _ = rebuild(menu.anchors | prior_kept)
    physical = cell_shifts(prior_words, prior["witness"])
    kept = prior_kept & target
    initial = len(kept)
    witness = remap_witness(prior["witness"], menu.removable - kept, menu, rebuild,
                            rows, alphabet, physical)["witness"]
    output = {"controls": control_receipt, "target_size": len(target),
              "initial_target_overlap": initial, "lower_bound": previous["lower_bound"],
              "passes": [], "attempts": [], "column_ids": keys}

    def add_uniform():
        nonlocal witness
        words, _ = rebuild(menu.anchors | kept)
        shifts = cell_shifts(words, witness)
        extra = uniform(menu, target - kept, shifts)
        if extra:
            kept.update(extra)
            witness = remap_witness(witness, menu.removable - kept, menu, rebuild,
                                    rows, alphabet, shifts)["witness"]
        return sorted(extra)

    try:
        for index in range(3):
            previous_size = len(kept)
            current = {"pass": index + 1, "uniform_at_start": add_uniform(), "uniform_after_steps": []}
            output["passes"].append(current)
            for column in sorted(target - kept):
                if column in kept:
                    continue
                checkpoint(deadline)
                limit = min(deadline, process_time() + 4)
                candidate = menu.anchors | kept | {column}
                words, _ = rebuild(candidate)
                assert words == menu.partition(candidate)
                trial = decide_tagged(words, menu.rows, words, rows, 83, alphabet, 35124, limit,
                                      run_integer=False, warm_decks=witness["reset_decks"], dfs_seconds=1)
                result = {"column": column, "status": trial["status"], "capped": trial.get("capped", False)}
                output["attempts"].append(result)
                if "witness" in trial:
                    witness = trial["witness"]
                    kept.add(column)
                    current["uniform_after_steps"].append(add_uniform())
            if kept == target or len(kept) == previous_size:
                break
    except BudgetReached:
        output["capped"] = True
    targets, _ = rebuild(menu.anchors | kept)
    physical = cell_shifts(targets, witness)
    extra = uniform(menu, menu.removable - kept, physical)
    candidate = remap_witness(witness, menu.removable - kept - extra, menu, rebuild,
                              rows, alphabet, physical)
    best = candidate if len(candidate["deletions"]) < len(prior["deletions"]) else prior
    output.update({"target_columns_retained": sorted(kept), "additional_uniform_columns": sorted(extra),
                   "selected": best, "upper_bound": len(best["deletions"])})
    output["exact"] = output["upper_bound"] == output["lower_bound"]
    output["cpu_seconds"] = process_time() - start
    save("constructive_incremental", output)
    data = json.loads((RESULTS / "constructive_incremental.json").read_text())
    selected = data["selected"]
    all_kept = menu.anchors | (menu.removable - set(selected["deletions"]))
    words, links = rebuild(all_kept)
    assert links == selected["replayed_links"]
    assert verify_physical(selected["witness"], words, rows, alphabet) == selected["replay"]
    output["serialized_replay"] = True
    output["cpu_seconds"] = process_time() - start
    save("constructive_incremental", output)
    print(output["lower_bound"], output["upper_bound"], output["exact"], len(kept), len(extra),
          len(output["attempts"]), output["cpu_seconds"])


if __name__ == "__main__":
    run()
