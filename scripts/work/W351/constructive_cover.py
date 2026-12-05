"""Combine independently checked column proofs into stronger repair bounds."""

import argparse
from collections import Counter
from itertools import combinations
import json
import resource
from time import process_time

from column_repair import eye_menu, first_collision
from repair_witness import at_68, hit_candidate, smallest_supports
from screen import RESULTS, save
from split_start import (
    BudgetReached, build_integers, checkpoint, integer_proofs, replay_certificate, transitions,
)
from tagged_decks import decide_tagged, verify_physical


def direct_cover(supports, count, deadline):
    clauses = tuple(sorted(sum(1 << c for c in support) for support in supports))
    cache = set()
    nodes = 0

    def possible(remaining, slots):
        nonlocal nodes
        nodes += 1
        if nodes % 32 == 1:
            checkpoint(deadline)
        if not remaining:
            return True
        if not slots or not remaining[0]:
            return False
        key = remaining, slots
        if key in cache:
            return False
        ordered = sorted(remaining, key=lambda x: bin(x).count("1"))
        chosen = 0
        disjoint = 0
        for clause in ordered:
            if not (chosen & clause):
                chosen |= clause
                disjoint += 1
                if disjoint > slots:
                    cache.add(key)
                    return False
        frequency = Counter()
        for clause in remaining:
            while clause:
                bit = clause & -clause
                frequency[bit] += 1
                clause ^= bit
        bit = min(frequency, key=lambda b: (-frequency[b], b))
        positive = tuple(c for c in remaining if not (c & bit))
        if possible(positive, slots - 1):
            return True
        negative = tuple(sorted({c & ~bit for c in remaining}))
        if possible(negative, slots):
            return True
        cache.add(key)
        return False

    return possible(clauses, count), nodes


def controls():
    menus = (
        ({0, 1}, {1, 2}, {0, 2}),
        ({0, 1}, {2, 3}, {4, 5}),
        ({0, 1, 2}, {0, 3}, {1, 3, 4}, {2, 5}, {4, 5}, {2, 4}, {1, 5, 6}),
    )
    cases = 0
    for supports in menus:
        menu = sorted(set().union(*supports))
        for n in range(len(menu) + 1):
            expected = any(all(set(candidate) & clause for clause in supports)
                           for candidate in combinations(menu, n))
            calculated = hit_candidate(supports, menu, n, (), float("inf"))
            independent, _ = direct_cover(supports, n, float("inf"))
            assert (calculated is not None) == independent == expected
            if calculated is not None:
                assert len(calculated) <= n and all(set(calculated) & clause for clause in supports)
            cases += 1
    return cases


def run(expanded=False):
    control_count = controls()
    started = process_time()
    cpu_cap = 85 if expanded else 210
    resource.setrlimit(resource.RLIMIT_CPU, (cpu_cap, cpu_cap))
    deadline = started + cpu_cap - 12
    name = "constructive_100_2"
    menu, rebuild, rows, keys = eye_menu(name)
    alphabet = tuple(sorted(set().union(*menu.rows)))
    early = json.loads((RESULTS / f"{name}_column_repair.json").read_text())
    later = json.loads((RESULTS / f"{name}_repair_witness.json").read_text())
    inputs = early["states"] + later["new_proofs"]
    if expanded:
        previous = json.loads((RESULTS / "constructive_cover.json").read_text())
        inputs += previous["new_proofs"]
    supports = smallest_supports(inputs)
    for support, proof in supports.items():
        w, _ = rebuild(menu.anchors | set(support))
        replay_certificate(proof, w, rows, None, retag=True)
    data = {"controls": control_count, "replayed_input_supports": len(supports),
            "lower_bound": early["certified_lower_bound"], "initial_upper_bound": later["upper_bound"],
            "counts": [], "new_proofs": [], "attempts": []}
    tried = set()
    best = None

    def add_proofs(proofs, candidate, kept, words):
        count = 0
        for proof in proofs:
            checkpoint(deadline)
            support = menu.dependencies(proof, words, kept)
            if any(previous <= set(support) for previous in supports):
                continue
            reduced, _ = rebuild(menu.anchors | set(support))
            replay_certificate(proof, reduced, rows, None, retag=True)
            supports[frozenset(support)] = proof
            data["new_proofs"].append({"deletions": candidate, "support": support, "proof": proof})
            count += 1
        return count

    try:
        if expanded:
            tagged = json.loads((RESULTS / "constructive_100_2_all_tagged.json").read_text())
            full = menu.anchors | menu.removable
            words = menu.partition(full)
            data["added_unmodified_graph_supports"] = add_proofs(
                tagged["integers"]["star_certificates"], (), full, words)
        total_tested = 0
        for count in range(data["lower_bound"], 11):
            n_tested = 0
            while n_tested < (32 if expanded else 8):
                checkpoint(deadline)
                if expanded and total_tested >= 32:
                    raise BudgetReached
                candidate = hit_candidate(supports, menu.removable, count, tried, deadline)
                if candidate is None:
                    # Previously tried collision-free states are still potentially feasible.
                    literal = hit_candidate(supports, menu.removable, count, (), deadline)
                    possible, nodes = direct_cover(supports, count, deadline)
                    assert (literal is not None) == possible
                    data["counts"].append({"deletions": count, "exhausted": not possible,
                                           "independent_nodes": nodes})
                    if not possible:
                        data["lower_bound"] = count + 1
                    break
                n_tested += 1
                total_tested += 1
                tried.add(candidate)
                kept = menu.anchors | (menu.removable - set(candidate))
                words, links = rebuild(kept)
                assert words == menu.partition(kept)
                if expanded:
                    generators, refs = transitions(words, menu.rows, menu.cards, retag=True)
                    lattice = build_integers(generators, deadline)
                    _, collision = integer_proofs(lattice, menu.cards, refs, words, rows, deadline, retag=True)
                    proofs = collision["star_certificates"]
                else:
                    proof = first_collision(menu, words, deadline)
                    proofs = [proof] if proof else []
                if proofs:
                    assert add_proofs(proofs, candidate, kept, words)
                    continue
                attempt = {"deletions": candidate, "moduli": []}
                data["attempts"].append(attempt)
                for m, cap in ((83, 18), (68, 6)):
                    limit = min(deadline, process_time() + cap)
                    try:
                        if m == 83:
                            trial = decide_tagged(words, menu.rows, words, rows, 83, alphabet, 35124, limit,
                                                  run_integer=False)
                        else:
                            trial = at_68(words, menu.rows, words, rows, alphabet, limit)
                    except BudgetReached:
                        trial = {"status": "UNKNOWN", "capped": True}
                    attempt["moduli"].append([m, trial["status"], trial.get("capped", False)])
                    if "witness" in trial:
                        best = {"deletions": candidate, "witness": trial["witness"], "replayed_links": links,
                                "replay": trial["replay"]}
                        break
                if best:
                    break
            if best:
                break
    except BudgetReached:
        data["capped"] = True
    if best:
        final_words, links = rebuild(menu.anchors | (menu.removable - set(best["deletions"])))
        assert verify_physical(best["witness"], final_words, rows, alphabet) == best["replay"]
        assert links == best["replayed_links"]
        data["selected"] = best
    data["upper_bound"] = len(best["deletions"]) if best else later["upper_bound"]
    data["exact"] = data["upper_bound"] == data["lower_bound"]
    data["catalogue"] = name
    data["cpu_seconds"] = process_time() - started
    save("constructive_cover_expanded" if expanded else "constructive_cover", data)
    print(data["lower_bound"], data["upper_bound"], data["counts"],
          len(data["new_proofs"]), len(data["attempts"]), data["cpu_seconds"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expanded", action="store_true")
    run(parser.parse_args().expanded)
