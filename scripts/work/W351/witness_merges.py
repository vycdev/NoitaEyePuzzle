"""Find coarser reset-deck partitions starting from independently checked decks."""

import argparse
from itertools import combinations
import json
import resource
from time import process_time

from reset_groups import coarsens, completion, grouped_rows, obstruction, replay
from screen import RECIPES, RESULTS, graph_inputs, save
from split_start import BudgetReached, checkpoint
from tagged_decks import decide_tagged, verify_physical


def one_merge(labels, rows, witness):
    reset = witness["reset_decks"]
    footprints = {}
    groups = sorted(set(labels))
    for group in groups:
        panels = [p for p, g in enumerate(labels) if g == group]
        deck = reset[panels[0]]
        assert all(reset[p] == deck for p in panels)
        glyphs = set().union(*(rows[p] for p in panels))
        footprints[group] = ({glyph: deck.index(glyph) for glyph in glyphs},
                             {i: glyph for i, glyph in enumerate(deck) if glyph in glyphs})
    candidates = []
    for a, b in combinations(groups, 2):
        score = 0
        for first, second in zip(footprints[a], footprints[b]):
            score += sum(first[key] != second[key] for key in first.keys() & second.keys())
        reshape = {}
        merged = tuple(reshape.setdefault(a if g == b else g, len(reshape)) for g in labels)
        candidates.append((score, merged))
    return sorted(candidates)


def improve(words, rows, other_words, other_rows, alphabet, initial, proofs, lower, seed, deadline):
    prime = len(alphabet)
    known = list(proofs)
    for x in known:
        checkpoint(deadline)
        replay(x["proof"], other_words, other_rows, x["partition"])
    current = initial
    attempts = []
    output = {"attempts": attempts, "new_proofs": [], "steps": [], "lower_bound": lower}
    try:
        while max(current["partition"]) + 1 > lower:
            checkpoint(deadline)
            taken = 0
            next_witness = None
            for score, labels in one_merge(current["partition"], rows, current["witness"]):
                checkpoint(deadline)
                if any(coarsens(labels, proof["partition"]) for proof in known):
                    continue
                cards, generators, refs = grouped_rows(words, rows, labels)
                proof = obstruction(cards, generators, refs, words, rows, labels, deadline)
                info = {"partition": labels, "merge_score": score}
                attempts.append(info)
                taken += 1
                if proof:
                    replay(proof["proof"], other_words, other_rows, proof["partition"])
                    output["new_proofs"].append(proof)
                    known.append(proof)
                    info["status"] = "INTEGER_COLLISION"
                else:
                    try:
                        trial = completion(cards, generators, words, rows, other_words, other_rows,
                                           labels, prime, alphabet, seed + len(attempts) - 1,
                                           min(deadline, process_time() + 8),
                                           warm_decks=current["witness"]["reset_decks"])
                    except BudgetReached:
                        trial = None
                    if trial:
                        next_witness = {"partition": labels, "merge_score": score, **trial}
                        info["status"] = "FEASIBLE"
                        break
                    info["status"] = "UNKNOWN"
                if taken == 8:
                    break
            if next_witness is None:
                break
            current = next_witness
            output["steps"].append(current["partition"])
    except BudgetReached:
        output["capped"] = True
    distinct = len(set(map(tuple, current["witness"]["reset_decks"])))
    output.update(upper_bound=distinct, selected=current, exact=distinct == lower)
    return output


def controls():
    checked = []
    for size in (3, 5):
        alphabet = tuple(range(size))
        decks = [alphabet, alphabet, alphabet[::-1]]
        word = (0,) * size
        words = (word,) * 3
        rows = tuple(tuple(d[(t + 1) % size] for t in range(size)) for d in decks)
        supplied = {"orbit_size": size, "reset_decks": decks, "action_scalars": [(0, 1)]}
        verify_physical(supplied, words, rows, alphabet)
        result = decide_tagged(words, rows, words, rows, size, alphabet, 35400, float("inf"))
        assert result["status"] == "FEASIBLE"
        # Preserve the physical input decks as a warm start for the dissimilarity ordering.
        warm = {"partition": (0, 1, 2), "witness": supplied}
        ranked = one_merge(warm["partition"], rows, supplied)
        assert ranked[0] == (0, (0, 0, 1))
        merged = improve(words, rows, words, rows, alphabet, warm, (), 2, 35400, float("inf"))
        assert merged["exact"] and merged["upper_bound"] == 2 and len(merged["attempts"]) == 1
        checked.append({"size": size, "ranked_merges": ranked, "upper_bound": merged["upper_bound"]})
    return checked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", *RECIPES))
    parser.add_argument("scope", nargs="?", choices=("all", "anchor"))
    args = parser.parse_args()
    if args.stage == "controls":
        data = controls()
        save("merge_controls", data)
        print(data)
        return
    start = process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (110, 110))
    identifier = f"{args.stage}_{args.scope}"
    old = json.loads((RESULTS / f"{identifier}_reset_groups.json").read_text())
    bounds = old["independent_replay"]
    if bounds["exact"]:
        print(identifier, "earlier bounds already exact", bounds["lower_bound"])
        return
    tagged = json.loads((RESULTS / f"{identifier}_tagged.json").read_text())
    words, rows, other_words, other_rows, graph = graph_inputs(args.stage, args.scope)
    alphabet = tuple(sorted(set().union(*rows)))
    initial = old.get("selected", {"partition": tuple(range(len(rows))), "witness": tagged["witness"]})
    data = improve(words, rows, other_words, other_rows, alphabet, initial, old["proof_cores"],
                   bounds["lower_bound"], tagged["seed"] + 300, start + 101)
    name = f"{identifier}_reset_merge"
    save(name, data)
    data = json.loads((RESULTS / f"{name}.json").read_text())
    selected = data["selected"]
    data["replay"] = verify_physical(selected["witness"], other_words, other_rows, alphabet)
    data["checked_links"] = graph["direct_links"]
    data["cpu_seconds"] = process_time() - start
    save(name, data)
    print(identifier, data["lower_bound"], data["upper_bound"], len(data["steps"]),
          data["cpu_seconds"], len(data["attempts"]))


if __name__ == "__main__":
    main()
