"""Fit two independently charted registered copies without source names."""

import random
import time
from collections import Counter
from itertools import combinations

from residue import Residues, letter_assignment, subtract, value
from design import BOUNDARY, RESULTS, SOURCE_WIDTH, WORK, load, no_doubles, record, save, substitute, tagged, utc
from unknown_source import (DELTAS, RANK, different_chart, extend_source, finish_chart,
                            kind_of, merge, origin_schedule, phase_forms, scripts)

SEED = 1610601


def register(a, b, alphabet, length, center, script):
    """Unify stable tagged slots across charts, preserving each local bijection."""
    namespace = 3 * len(alphabet)
    tagged_b = [label + namespace for label in b]
    decoded_a = list(a)
    originals, events = origin_schedule(length, center, script)
    if len(originals) < len(b):
        return None, {"status": "short_model"}
    stable, same_letters = [], []
    history = [-2, -1] + originals
    for jb, ia in enumerate(originals[:len(b)]):
        if ia is None:
            continue
        steady = history[jb:jb + 2] == [ia - 2, ia - 1]
        if ia >= len(decoded_a):
            assert steady and ia == len(decoded_a)
            decoded_a.append(tagged_b[jb])
        arrow = decoded_a[ia], tagged_b[jb]
        (stable if steady else same_letters).append(arrow)
    kinds, type_groups = merge(set(decoded_a) | set(tagged_b), stable)
    actual_sides = [set(node // namespace for node in group) for group in type_groups]
    if any(len(side_set) != len(group) for side_set, group in zip(actual_sides, type_groups)):
        return None, {"status": "relative_chart_conflict"}
    clean_kinds = [kinds[label] for label in decoded_a]
    edited_kinds = [kinds[label] for label in tagged_b]
    if not no_doubles(clean_kinds):
        return None, {"status": "implied_double"}
    letter_groups, members = merge(set(kinds.values()), [(kinds[x], kinds[y]) for x, y in same_letters])
    if any(sum(side in actual_sides[ref] for ref in cluster) > 3
           for cluster in members for side in range(2)):
        return None, {"status": "too_many_distinct_tags"}
    return (events, clean_kinds, edited_kinds, letter_groups, members, actual_sides), None


def clauses_for(a, b, events, group, script, sites, length, center):
    different = [((group[b[j]], group[a[center + site]]),)
                 for site, kind, j in events if kind == "substitution"]
    if len(script) == 2:
        delta = sum(DELTAS[k] for _, k in script)
        for lower in scripts(sites):
            if len(lower) > 1:
                break
            if delta != sum(DELTAS[k] for _, k in lower):
                continue
            lower_origins, _ = origin_schedule(length, center, lower)
            different.append(tuple((group[b[j]], group[a[i]])
                                   for j, i in enumerate(lower_origins[:len(b)]) if i is not None))
    return sorted({tuple(sorted({tuple(sorted(pair)) for pair in clause if pair[0] != pair[1]}))
                   for clause in different})


def materialize(a, b, resolved, length, center, alphabet, events):
    first, free_a = finish_chart(dict(zip(resolved["a"], a)), alphabet)
    second, free_b = finish_chart(dict(zip(resolved["b"], b)), alphabet)
    if first == second:
        if len(free_a) >= 2:
            different_chart(first, free_a)
        else:
            different_chart(second, free_b)
    text = extend_source("".join(kind[0] for kind in resolved["a"]), alphabet, length)
    edits = [(site, kind, None if kind == "deletion" else resolved["b"][j][0])
             for site, kind, j in events]
    edited = text
    for edit in reversed(edits):
        edited = substitute(edited, edit, center)
    assert first != second
    assert [first[kind] for kind in tagged(text)][:len(a)] == a
    assert [second[kind] for kind in tagged(edited)][:len(b)] == b
    assert no_doubles(tagged(text)) and no_doubles(tagged(edited))
    return {"status": "viable", "intact": text, "edited": edited, "edits": edits,
            "a_chart": [[*kind, g] for kind, g in sorted(first.items())],
            "b_chart": [[*kind, g] for kind, g in sorted(second.items())]}


def fit_script(a, b, alphabet, length, center, script, sites, deadline, rng):
    geometry, early = register(a, b, alphabet, length, center, script)
    if early is not None:
        return early
    events, clean_kinds, edited_kinds, groups, members, sides = geometry
    clauses = clauses_for(clean_kinds, edited_kinds, events, groups, script, sites, length, center)
    if () in clauses:
        return {"status": "required_letter_change_impossible"}
    phases, equal = phase_forms(clean_kinds, edited_kinds, groups)
    unequal = [subtract(phases[x], phases[y]) for group in members for x, y in combinations(group, 2)
               if sides[x] & sides[y]]
    system = Residues(len(members), equal, unequal, deadline)
    if not system.count:
        return {"status": "phase_budget" if system.capped else "phase_inconsistent"}
    slots = [tuple(x for x in alphabet if RANK[x] % 3 == r) for r in range(3)]
    trials, unresolved = 0, system.capped
    for index in system.indices(rng):
        if time.process_time() >= deadline:
            break
        trials += 1
        vector = system.vector(index)
        ranks = [1 if vector[0] & (1 << i) else 2 if vector[1] & (1 << i) else 0
                 for i in range(len(members))]
        tag = {kind: value(expression, vector) for kind, expression in phases.items()}
        masks = [sum(1 << (3 * s + tag[kind]) for kind in row for s in sides[kind]) for row in members]
        assignment, capped = letter_assignment(ranks, masks, slots, clauses, deadline, phase_count=6)
        unresolved |= capped
        if assignment is not None:
            resolved = {"a": [(assignment[groups[k]], tag[k]) for k in clean_kinds],
                        "b": [(assignment[groups[k]], tag[k]) for k in edited_kinds]}
            witness = materialize(a, b, resolved, length, center, alphabet, events)
            return witness | {"residue_trials": trials, "residue_vectors": system.count}
    complete = trials == system.count and not unresolved
    return {"status": "letter_exhausted" if complete else "letter_budget",
            "residue_trials": trials, "residue_vectors": system.count}


def assess_ab(a, b, alphabet, ident, length=SOURCE_WIDTH, center=BOUNDARY, sites=range(4)):
    # At least one chart can have two unused slots swapped if the default
    # completions coincide. This holds automatically in the full-size framing.
    assert min(len(set(a)), len(set(b))) <= 3 * len(alphabet) - 2
    deadline = time.process_time() + 8.0
    rows = []
    for number, script in enumerate(scripts(sites)):
        if time.process_time() >= deadline:
            row = {"status": "case_budget"}
        else:
            rng = random.Random(f"{SEED}:{ident}:{number}")
            row = fit_script(a, b, alphabet, length, center, script, sites, deadline, rng)
        rows.append(row | {"script": script, "class": kind_of(script)})
    return rows


def main():
    utc_begin, clock = utc(), time.perf_counter()
    packet_path = WORK / "anonymous.json"
    assert load(RESULTS / "source_free_seal.json")["packets"] == record(packet_path)
    packets = load(packet_path)
    calls = {}
    statuses = Counter()
    for ident, packet in packets.items():
        a, b = packet["observed"][:2]
        calls[ident] = assess_ab(a, b, packet["alphabet"], ident)
        statuses.update(row["status"] for row in calls[ident])
    receipt = {"packets": record(packet_path),
               "answers": save(WORK / "two_source_free_calls.json", calls, compact=True),
               "script_checks": sum(statuses.values()), "statuses": statuses,
               "start_utc": utc_begin, "end_utc": utc(), "seconds": time.perf_counter() - clock}
    save(RESULTS / "two_source_free_seal.json", receipt)
    print(receipt)


if __name__ == "__main__":
    main()
