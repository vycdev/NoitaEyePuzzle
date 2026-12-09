"""Enumerate all trie-preserving single substitutions in the second crib."""

import json
from collections import Counter, defaultdict
from time import perf_counter

from guards import coindexed_map, left_to_right
from model import emit_physical, inverse, probe, read_trace, utc, verify
from neighbors import neighborhood
from orbits import absolute_guards, iterate_zero
from screen import (FIRST_WIDTH, LETTERS, PANELS, RESULTS, candidates, common_prefix,
                    dump, evidence, load_inputs, make_plant)

FRAMINGS = ("raw", "headless")
MENUS = ("uniform", "single_exchange")


def index_projections(left, right, head_count, n):
    branch = head_count + FIRST_WIDTH
    later_left = left[branch + 1:]
    identity = list(range(n))
    table = defaultdict(list)
    first_guards = set()
    for head_guard in range(n) if head_count else (None,):
        delta = (coindexed_map(identity, head_guard, left[0], right[0])[0] if head_count else identity)
        if any(delta[a] != b for a, b in zip(left[head_count:branch], right[head_count:branch])):
            continue
        first_guards.add(head_guard)
        right_in_left = delta.index(right[branch])
        if left[branch] == right_in_left:
            continue
        for g in range(n):
            moved, branch_changed = coindexed_map(delta, g, left[branch], right[branch])
            assert branch_changed
            physical = tuple(moved[x] for x in later_left)
            predicted = tuple(delta[left_to_right(x, g, left[branch], right_in_left)] for x in later_left)
            assert physical == predicted
            table[predicted].append((head_guard, g))
    return first_guards, table


def setup(index, plant, guards):
    n = len(plant.base)
    bank = set(plant.bank)
    settings = {}
    for framing in FRAMINGS:
        raw = int(framing == "raw")
        left, right = plant.arms[f"{framing}_true"]
        first_guards, projections = index_projections(left, right, raw, n)
        truth_suffix = tuple(right[raw + FIRST_WIDTH + 1:])
        expected = guards[f"{framing}_true"]["joint_signatures"]
        assert len(projections[truth_suffix]) == expected
        settings[framing] = (left[:raw + FIRST_WIDTH + 1], first_guards, projections,
                             {menu: defaultdict(list) for menu in MENUS})
    bases = {"uniform": ((j, b) for j, b in enumerate(candidates(plant, index)) if j > 0),
             "single_exchange": (([i, j], b) for i, j, b in neighborhood(plant.base) if b.index(0) not in bank)}
    for menu, entries in bases.items():
        for label, base in entries:
            for framing, (prefix, first_guards, _, buckets) in settings.items():
                path = absolute_guards(plant.reset, prefix, iterate_zero(base))
                g0 = path[0] if framing == "raw" else None
                if g0 in first_guards:
                    buckets[menu][g0, path[-1]].append((label, base))
    return settings


def mutate(original, trie, depths, clock, replacement):
    a, b = PANELS
    target = trie[clock][b]
    parent = trie[clock - 1][b]
    affected = [panel for panel in trie[clock] if trie[clock][panel] == target]
    siblings = [panel for panel in trie[clock]
                if trie[clock - 1][panel] == parent and trie[clock][panel] != target]
    assert a not in affected and original[b][clock] != replacement
    if any(original[panel][clock] == replacement for panel in siblings):
        return None
    altered = [word.copy() for word in original]
    for panel in affected:
        altered[panel][clock] = replacement
    assert all(common_prefix(altered[x], altered[y]) == depth for (x, y), depth in depths.items())
    assert sum(r != s for r, s in zip(altered[a][FIRST_WIDTH + 1:], altered[b][FIRST_WIDTH + 1:clock + 1])) == 1
    return altered[b]


def grade_variant(plant, framing, guard_info, original_right, altered_right, clock, replacement, tally, witnesses):
    raw = int(framing == "raw")
    _, _, projections, buckets = guard_info
    left, original_wire = plant.arms[f"{framing}_true"]
    if raw:
        head = read_trace(inverse(plant.base), inverse(plant.reset), original_wire[:1])
    else:
        head = []
    true_readers = head + altered_right[:len(left) - raw]
    right = emit_physical(plant.base, plant.reset, true_readers)
    branch = raw + FIRST_WIDTH
    assert right[:branch + 1] == original_wire[:branch + 1]
    assert right[raw + clock] != original_wire[raw + clock]
    assert all(a != b for a, b in zip(right, right[1:]))
    bank = set(plant.bank)
    back_reset = inverse(plant.reset)
    truth = probe(plant.base, plant.reset, left, right, raw, FIRST_WIDTH)
    verify(plant.base, inverse(plant.base), plant.reset, back_reset, left, right, raw, FIRST_WIDTH, truth)
    assert truth[5] == (True, False, False) and list(truth[1]) == true_readers
    signatures = projections.get(tuple(right[branch + 1:]), ())
    tally["variants"] += 1
    tally["rejected_at_truth"] += 1
    tally["abstract_escape_variants"] += bool(signatures)
    counts = {}
    for menu in MENUS:
        physical_matches = legal_matches = 0
        for signature in signatures:
            for label, alt in buckets[menu].get(signature, ()):
                scored = probe(alt, plant.reset, left, right, raw, FIRST_WIDTH)
                verify(alt, inverse(alt), plant.reset, back_reset, left, right, raw, FIRST_WIDTH, scored)
                assert scored[5] == (True, True, True)
                legal = all(r in bank for r in scored[0] + scored[1])
                physical_matches += 1
                legal_matches += legal
                categories = ["first_escape"]
                if legal:
                    categories.append("first_bank_legal_escape")
                for category in categories:
                    destination = (framing, menu, category)
                    if destination not in witnesses:
                        snapshot = evidence(alt, plant, framing, left, right, scored, label)
                        snapshot.update({"body_clock": clock, "prior_slot": original_right[clock],
                                         "replacement_slot": replacement,
                                         "prior_letter": LETTERS[plant.bank.index(original_right[clock])],
                                         "replacement_letter": LETTERS[plant.bank.index(replacement)],
                                         "bank_legal": legal, "generating_base": plant.base,
                                         "mutated_generating_reader_pairs": list(zip(truth[0], truth[1]))})
                        witnesses[destination] = snapshot
        tally[f"{menu}_escape_variants"] += bool(physical_matches)
        tally[f"{menu}_physical_passes"] += physical_matches
        tally[f"{menu}_bank_escape_variants"] += bool(legal_matches)
        tally[f"{menu}_bank_passes"] += legal_matches
        counts[menu] = legal_matches
    return counts


def main():
    start_utc, start = utc(), perf_counter()
    lengths, trie, depths, runes = load_inputs()
    guard_rows = json.loads((RESULTS / "guards.json").read_text(encoding="utf-8"))["rows"]
    rows = []
    witnesses = {}
    sums = {framing: Counter() for framing in FRAMINGS}
    for i, (rune, text) in enumerate(runes):
        plant = make_plant(i, lengths, trie, depths, rune, text)
        setup_by_arm = setup(i, plant, guard_rows[i]["arms"])
        inv_base, inv_reset = inverse(plant.base), inverse(plant.reset)
        a, b = PANELS
        last = FIRST_WIDTH + 1 + plant.source["second_width"]
        # Width 16 reaches body index 25, which is raw index 26.
        original = [read_trace(inv_base, inv_reset, wire[:max(26, last + 1)])[1:] for wire in plant.raw_true]
        assert original[a][FIRST_WIDTH + 1:last] == original[b][FIRST_WIDTH + 1:last]
        tallies = {framing: Counter() for framing in FRAMINGS}
        omitted = 0
        bank_escapes = {framing: [] for framing in FRAMINGS}
        for clock in range(FIRST_WIDTH + 1, last):
            for replacement in plant.bank:
                if replacement == original[b][clock]:
                    continue
                modified = mutate(original, trie, depths, clock, replacement)
                if modified is None:
                    omitted += 1
                    continue
                for framing in FRAMINGS:
                    found = grade_variant(plant, framing, setup_by_arm[framing], original[b], modified,
                                          clock, replacement, tallies[framing], witnesses)
                    if any(found.values()):
                        bank_escapes[framing].append([clock, replacement, found])
        for framing, tally in tallies.items():
            sums[framing].update(tally)
        rows.append({"packet": i + 1, "omitted_sibling_collisions": omitted, "arms": tallies,
                     "variants_with_bank_escapes": bank_escapes})
        print(f"Packet {i + 1:02d}: raw abstract escapes {tallies['raw']['abstract_escape_variants']}; "
              f"raw bank-legal local escapes {tallies['raw']['single_exchange_bank_escape_variants']}", flush=True)
    dump("mutations.json", {"utc_start": start_utc, "utc_end": utc(), "elapsed_seconds": perf_counter() - start,
                            "summary": sums, "rows": rows, "witnesses": {"/".join(k): v for k, v in witnesses.items()}})
    print(json.dumps(sums, indent=2))


if __name__ == "__main__":
    main()
