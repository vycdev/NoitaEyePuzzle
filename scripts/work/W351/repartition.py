"""Try feasible regroupings at the certified minimum number of reset decks."""

import argparse
from itertools import combinations
import json
import resource
from time import process_time

from reset_groups import coarsens, completion, grouped_rows, independent_cover
from reset_groups import obstruction, ordered_partitions, replay
from screen import RECIPES, RESULTS, graph_inputs, save
from split_start import BudgetReached, checkpoint
from witness_merges import controls as merge_controls


def distances(rows, decks):
    charts = [{g: deck.index(g) for g in set(row)} for row, deck in zip(rows, decks)]
    reverse = [{site: g for g, site in chart.items()} for chart in charts]
    scores = {}
    for p, q in combinations(range(len(rows)), 2):
        score = 0
        for direction in (charts, reverse):
            left, right = direction[p], direction[q]
            score += sum(left[i] != right[i] for i in left.keys() & right.keys())
        scores[p, q] = score
    return scores


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalogue", choices=tuple(RECIPES))
    parser.add_argument("scope", choices=("all", "anchor"))
    args = parser.parse_args()
    control = merge_controls()
    start = process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (115, 115))
    deadline = start + 101
    name = f"{args.catalogue}_{args.scope}"
    primary = json.loads((RESULTS / f"{name}_reset_groups.json").read_text())
    merge = json.loads((RESULTS / f"{name}_reset_merge.json").read_text())
    if merge["exact"]:
        print(name, "earlier bounds already exact", merge["lower_bound"])
        return
    words, rows, other_words, other_rows, graph = graph_inputs(args.catalogue, args.scope)
    alphabet = tuple(sorted(set().union(*rows)))
    selected = merge["selected"]
    warm_decks = selected["witness"]["reset_decks"]
    proofs = primary["proof_cores"] + merge["new_proofs"]
    initial_proof_count = len(proofs)
    for proof in proofs:
        replay(proof["proof"], other_words, other_rows, proof["partition"])
    lower = merge["lower_bound"]
    scores = distances(rows, warm_decks)
    ordering = []
    for labels in ordered_partitions(len(rows)):
        if max(labels) + 1 == lower and not any(coarsens(labels, proof["partition"]) for proof in proofs):
            distance = sum(cost for (p, q), cost in scores.items() if labels[p] == labels[q])
            ordering.append((distance, labels))
    output = {"controls": control, "candidates_at_floor": len(ordering), "attempts": [],
              "prior_lower": lower, "checked_links": graph["direct_links"]}
    try:
        for index, (distance, labels) in enumerate(sorted(ordering)[:8]):
            checkpoint(deadline)
            if any(coarsens(labels, proof["partition"]) for proof in proofs):
                continue
            cards, generators, refs = grouped_rows(words, rows, labels)
            proof = obstruction(cards, generators, refs, words, rows, labels, deadline)
            info = {"partition": labels, "distance": distance}
            output["attempts"].append(info)
            if proof:
                replay(proof["proof"], other_words, other_rows, proof["partition"])
                proofs.append(proof)
                info["status"] = "INTEGER_COLLISION"
                continue
            try:
                trial = completion(cards, generators, words, rows, other_words, other_rows,
                                   labels, 83, alphabet, 35500 + index, min(deadline, process_time() + 12),
                                   warm_decks=warm_decks, dfs_seconds=1)
            except BudgetReached:
                trial = None
            if trial:
                selected = {"partition": labels, **trial}
                info["status"] = "FEASIBLE"
                break
            info["status"] = "UNKNOWN"
    except BudgetReached:
        output["capped"] = True
    audit = independent_cover({"proof_cores": proofs, "selected": selected},
                              other_rows, other_words, alphabet, start + 113)
    output.update({"selected": selected, "independent_replay": audit, "cpu_seconds": process_time() - start,
                   "new_proofs": proofs[initial_proof_count:]})
    save(f"{name}_repartition", output)
    print(name, audit["lower_bound"], audit["upper_bound"], len(output["attempts"]), output["cpu_seconds"])


if __name__ == "__main__":
    main()
