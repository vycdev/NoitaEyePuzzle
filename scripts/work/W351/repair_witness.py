"""Revisit bounded repairs and preserve a checked attainable upper bound."""

import argparse
from collections import Counter
import json
import resource
from time import process_time

from column_repair import eye_menu, first_collision
from orbit_minimum import modular_forms
from screen import RESULTS, graph_inputs, save
from split_start import BudgetReached, build_integers, checkpoint, replay_certificate, transitions
from tagged_decks import decide_tagged, make_witness, solve_projected, tagged_data, verify_physical


def smallest_supports(proofs):
    unique = {}
    for entry in proofs:
        support = frozenset(entry["support"])
        unique.setdefault(support, entry["proof"])
    minima = {}
    for support in sorted(unique, key=lambda x: (len(x), sorted(x))):
        if not any(other <= support for other in minima):
            minima[support] = unique[support]
    return minima


def hit_candidate(supports, menu, target, tried, deadline):
    masks = tuple((sum(1 << c for c in support), tuple(sorted(support))) for support in supports)
    tried_masks = {sum(1 << c for c in state) for state in tried}
    examined = set()

    def visit(selected, size):
        if selected in examined:
            return None
        examined.add(selected)
        if len(examined) % 32 == 1:
            checkpoint(deadline)
        missing = [columns for mask, columns in masks if not (mask & selected)]
        if not missing:
            if selected not in tried_masks:
                return tuple(c for c in sorted(menu) if (selected >> c) & 1)
            candidates = sorted(menu)
        else:
            coverage = Counter(c for columns in missing for c in columns)
            smallest = min(missing, key=lambda x: (len(x), x))
            candidates = sorted(smallest, key=lambda c: (-coverage[c], c))
        if size == target:
            return None
        for c in candidates:
            if not ((selected >> c) & 1):
                found = visit(selected | (1 << c), size + 1)
                if found is not None:
                    return found
        return None

    return visit(0, 0)


def at_68(words, rows, other_words, other_rows, alphabet, deadline):
    modulus = 68
    _, cards = tagged_data(rows)
    indices = {card: i for i, card in enumerate(cards, 1)}
    generators, _ = transitions(words, rows, cards, retag=True)
    gauges = [{indices[p, row[0]]: 1} for p, row in enumerate(rows)]
    lattice = build_integers(generators + gauges, deadline)
    forms, details = modular_forms([row for row, _ in lattice.basis.values()], len(cards), modulus, deadline)
    if forms is None:
        return {"status": "UNSUPPORTED_RESIDUAL", **details}
    named = {card: forms[i] for card, i in indices.items()}
    coords, info = solve_projected(named, cards, modulus, 35292, deadline)
    if coords is None:
        return {"status": "UNKNOWN", **details, "search": info}
    witness = make_witness(words, rows, coords, modulus, alphabet)
    replay = verify_physical(witness, other_words, other_rows, alphabet)
    return {"status": "FEASIBLE", "witness": witness, "replay": replay, **details, "search": info}


def anchored_upper(name, menu, independent, rows, alphabet):
    anchor_words, _, _, _, _ = graph_inputs(name, "anchor")
    old = json.loads((RESULTS / f"{name}_anchor_orbit.json").read_text())
    witness = old["witness"]
    action = dict(witness["action_scalars"])
    cell_shifts = {(p, t): action[a] for p, word in enumerate(anchor_words) for t, a in enumerate(word, 1)}
    retained = {col for col in menu.removable
                if all(cell in cell_shifts for cell in menu.columns[col])
                and len({cell_shifts[cell] for cell in menu.columns[col]}) == 1}
    return remap_witness(witness, menu.removable - retained, menu, independent, rows, alphabet, cell_shifts)


def remap_witness(witness, removed, menu, independent, rows, alphabet, cell_shifts):
    kept = menu.anchors | (menu.removable - set(removed))
    words, links = independent(kept)
    d = {}
    for p, word in enumerate(words):
        for t, a in enumerate(word, 1):
            shift = cell_shifts[p, t]
            assert d.setdefault(a, shift) == shift
    witness = {**witness, "action_scalars": sorted(d.items())}
    return {"deletions": sorted(removed), "witness": witness, "replayed_links": links,
            "replay": verify_physical(witness, words, rows, alphabet)}


def run(name):
    start = process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (190, 190))
    old = json.loads((RESULTS / f"{name}_column_repair.json").read_text())
    assert old.get("independent_replay") and not old.get("exact")
    menu, independent, other_rows, keys = eye_menu(name)
    alphabet = tuple(sorted(set().union(*menu.rows)))
    deadline = start + 169
    lower = old["certified_lower_bound"]
    supports = smallest_supports(entry for entry in old["states"] if "proof" in entry)
    result = {"catalogue": name, "certified_lower_bound": lower, "checked_dependency_sets": 0,
              "attempts": [], "new_proofs": [], "column_ids": keys}
    tested = set()
    selected = None

    def attempt(removed, derive_proof):
        checkpoint(deadline)
        tested.add(removed)
        kept = menu.anchors | (menu.removable - set(removed))
        words, links = independent(kept)
        assert words == menu.partition(kept)
        if derive_proof:
            proof = first_collision(menu, words, deadline)
            if proof:
                support = menu.dependencies(proof, words, kept)
                reduced, _ = independent(menu.anchors | set(support))
                replay_certificate(proof, reduced, other_rows, None, retag=True)
                supports[frozenset(support)] = proof
                result["new_proofs"].append({"deletions": removed, "support": support, "proof": proof})
                return
        collected = {"deletions": removed, "moduli": []}
        result["attempts"].append(collected)
        for modulus, cap in ((83, 20), (68, 10)):
            limit = min(deadline, process_time() + cap)
            try:
                if modulus == 83:
                    trial = decide_tagged(words, menu.rows, words, other_rows, 83, alphabet, 35124, limit,
                                          run_integer=False)
                else:
                    trial = at_68(words, menu.rows, words, other_rows, alphabet, limit)
            except BudgetReached:
                trial = {"status": "UNKNOWN", "capped": True}
            collected["moduli"].append({"modulus": modulus, "status": trial["status"],
                                        "capped": trial.get("capped", False),
                                        "search": trial.get("completion", trial.get("search"))})
            if trial.get("witness"):
                return {"deletions": removed, "witness": trial["witness"], "replay": trial["replay"],
                        "replayed_links": links}
        return None

    try:
        # Retry already independently rebuilt unresolved states before the new support search.
        unresolved = {tuple(entry["deletions"]) for entry in old["states"] if "proof" not in entry}
        for removed in sorted(unresolved, key=lambda x: (len(x), x))[:8]:
            hit = attempt(removed, False)
            if hit is not None and (selected is None or len(removed) < len(selected["deletions"])):
                selected = hit
            if selected is not None and len(selected["deletions"]) == lower:
                break
        if selected is None or len(selected["deletions"]) > lower:
            for support, proof in supports.items():
                checkpoint(deadline)
                words, _ = independent(menu.anchors | support)
                replay_certificate(proof, words, other_rows, None, retag=True)
                result["checked_dependency_sets"] += 1
            ceiling = min(lower + 2, len(selected["deletions"]) - 1 if selected is not None else lower + 2)
            extra = 0
            for depth in range(lower, ceiling + 1):
                if selected is not None and len(selected["deletions"]) <= depth:
                    break
                while extra < 16:
                    candidate = hit_candidate(supports, menu.removable, depth, tested, deadline)
                    if candidate is None:
                        break
                    extra += 1
                    hit = attempt(candidate, True)
                    if hit is not None:
                        selected = hit
                        break
    except BudgetReached:
        result["capped"] = True
    if selected is None:
        selected = anchored_upper(name, menu, independent, other_rows, alphabet)
    result.update(selected=selected, upper_bound=len(selected["deletions"]),
                  cpu_seconds=process_time() - start)
    result["exact"] = result["upper_bound"] == lower
    output = f"{name}_repair_witness"
    save(output, result)
    stored = json.loads((RESULTS / f"{output}.json").read_text())
    chosen = stored["selected"]
    final_word, final_links = independent(menu.anchors | (menu.removable - set(chosen["deletions"])))
    assert final_links == chosen["replayed_links"]
    assert chosen["replay"] == verify_physical(chosen["witness"], final_word, other_rows, alphabet)
    result["serialized_replay"] = True
    result["cpu_seconds"] = process_time() - start
    save(output, result)
    print(name, result["certified_lower_bound"], result["upper_bound"], result["exact"],
          result["cpu_seconds"], result["attempts"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalogue", choices=("september_100_3", "constructive_100_2"))
    run(parser.parse_args().catalogue)
