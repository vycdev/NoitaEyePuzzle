"""Grow a reachable retained-column set from the constructive anchor graph."""

import json
import resource
from time import process_time

from column_repair import exact_control, eye_menu, first_collision
from repair_witness import remap_witness
from screen import RESULTS, save
from split_start import BudgetReached, checkpoint, replay_certificate
from tagged_decks import decide_tagged, verify_physical
from witness_merges import controls as transfer_controls


def run():
    controls = {"columns": [exact_control(False), exact_control(True)], "transfer": transfer_controls()}
    start = process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (120, 120))
    name = "constructive_100_2"
    menu, rebuild, rows, keys = eye_menu(name)
    alphabet = tuple(sorted(set().union(*menu.rows)))
    base = json.loads((RESULTS / f"{name}_anchor_tagged.json").read_text())
    old = json.loads((RESULTS / "constructive_cover_expanded.json").read_text())
    kept = set(menu.anchors)
    retained = []
    rejected = []
    result = {"controls": controls, "lower_bound": old["lower_bound"], "retained": retained,
              "rejected": rejected, "attempts": [], "column_ids": keys}
    scan_deadline = start + 53
    try:
        for column in sorted(menu.removable, key=lambda x: (-len(menu.columns[x]), x)):
            checkpoint(scan_deadline)
            candidate = kept | {column}
            words = menu.partition(candidate)
            proof = first_collision(menu, words, scan_deadline)
            if proof:
                support = menu.dependencies(proof, words, candidate)
                independent, _ = rebuild(menu.anchors | set(support))
                replay_certificate(proof, independent, rows, None, retag=True)
                rejected.append({"column": column, "support": support, "proof": proof})
            else:
                kept.add(column)
                retained.append(column)
    except BudgetReached:
        result["scan_capped"] = True
    deadline = start + 114
    best = None
    for additions in sorted({len(retained) * k // 100 for k in (100, 95, 85, 75, 50)}, reverse=True):
        if process_time() >= deadline:
            result["completion_capped"] = True
            break
        accepted = menu.anchors | set(retained[:additions])
        words, links = rebuild(accepted)
        assert words == menu.partition(accepted)
        trial = decide_tagged(words, menu.rows, words, rows, 83, alphabet, 35124,
                              min(deadline, process_time() + 12), run_integer=False,
                              warm_decks=base["witness"]["reset_decks"])
        result["attempts"].append({"retained_nonanchors": additions, "status": trial["status"],
                                   "capped": trial.get("capped", False), "links": links,
                                   "search": trial.get("completion")})
        if "witness" not in trial:
            continue
        witness = trial["witness"]
        shifts = dict(witness["action_scalars"])
        on_cells = {(p, t): shifts[a] for p, word in enumerate(words) for t, a in enumerate(word, 1)}
        extra = {col for col in menu.removable if all(cell in on_cells for cell in menu.columns[col])
                 and len({on_cells[cell] for cell in menu.columns[col]}) == 1}
        removed = menu.removable - accepted - extra
        if best is None or len(removed) < len(best["deletions"]):
            best = remap_witness(witness, removed, menu, rebuild, rows, alphabet, on_cells)
    if best:
        result["selected"] = best
    result["upper_bound"] = min(old["upper_bound"], len(best["deletions"]) if best else old["upper_bound"])
    result["cpu_seconds"] = process_time() - start
    save("constructive_retention", result)
    stored = json.loads((RESULTS / "constructive_retention.json").read_text())
    if "selected" in stored:
        best = stored["selected"]
        words, links = rebuild(menu.anchors | (menu.removable - set(best["deletions"])))
        assert verify_physical(best["witness"], words, rows, alphabet) == best["replay"]
        assert links == best["replayed_links"]
    result["serialized_replay"] = True
    result["cpu_seconds"] = process_time() - start
    save("constructive_retention", result)
    print(result["lower_bound"], result["upper_bound"], len(retained), len(rejected),
          result["cpu_seconds"], result["attempts"])


if __name__ == "__main__":
    run()
