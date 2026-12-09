"""Attribute joint rejections to the branch inequality or the copied suffix."""

import json
from collections import Counter
from time import perf_counter

from guards import left_to_right
from model import emit_physical, inverse, read_trace, utc
from mutations import MENUS
from neighbors import ARMS, neighborhood
from orbits import absolute_guards, iterate_zero
from screen import FIRST_WIDTH, RESULTS, candidates, dump, load_inputs, make_plant

GRADES = {(True, True): "both_pass", (False, True): "branch_only_fails",
          (True, False): "suffix_only_fails", (False, False): "both_fail"}


def initial_map(n, left, right, head_count, guard):
    if head_count:
        return [left_to_right(x, guard, left[0], right[0]) for x in range(n)]
    return list(range(n))


def decide(delta, branch_guard, left, right, clock):
    x = left[clock]
    z = delta.index(right[clock])
    same_branch = x == z
    same_suffix = all(delta[left_to_right(a, branch_guard, x, z)] == b
                      for a, b in zip(left[clock + 1:], right[clock + 1:]))
    return GRADES[not same_branch, same_suffix]


def classify(index, plant, expected, witnesses, audit):
    bank = set(plant.bank)
    reset_back = inverse(plant.reset)
    size = len(plant.base)
    by_arm = {}
    for arm in ARMS:
        left, right = plant.arms[arm]
        raw = int(arm.startswith("raw"))
        first_guards = {}
        for g in range(size) if raw else (None,):
            delta = initial_map(size, left, right, raw, g)
            if all(delta[a] == b for a, b in zip(left[raw:raw + FIRST_WIDTH], right[raw:raw + FIRST_WIDTH])):
                first_guards[g] = delta
        by_arm[arm] = first_guards
    menus = {"uniform": ((j, b) for j, b in enumerate(candidates(plant, index)) if j > 0),
             "single_exchange": (([i, j], b) for i, j, b in neighborhood(plant.base) if b.index(0) not in bank)}
    totals = {}
    for menu, cases in menus.items():
        tallies = {arm: {"first": dict.fromkeys(GRADES.values(), 0),
                         "first_and_bank": dict.fromkeys(GRADES.values(), 0)} for arm in ARMS}
        for label, base in cases:
            back = inverse(base)
            for arm in ARMS:
                left, right = plant.arms[arm]
                raw = int(arm.startswith("raw"))
                branch = raw + FIRST_WIDTH
                guards = absolute_guards(plant.reset, left[:branch + 1], iterate_zero(base))
                delta = by_arm[arm].get(guards[0] if raw else None)
                if delta is None:
                    continue
                outcome = decide(delta, guards[-1], left, right, branch)
                slots_a = read_trace(back, reset_back, left)
                slots_b = read_trace(back, reset_back, right)
                assert slots_a[raw:branch] == slots_b[raw:branch]
                assert not raw or slots_a[0] != slots_b[0]
                branch_good = slots_a[branch] != slots_b[branch]
                suffix_good = slots_a[branch + 1:] == slots_b[branch + 1:]
                assert outcome == GRADES[branch_good, suffix_good]
                audit["first_passing_components_replayed"] += 1
                legal = all(r in bank for r in slots_a + slots_b)
                tallies[arm]["first"][outcome] += 1
                tallies[arm]["first_and_bank"][outcome] += legal
                key = f"{arm}/{menu}/{outcome}"
                if outcome in ("branch_only_fails", "suffix_only_fails") and key not in witnesses:
                    assert emit_physical(base, plant.reset, slots_a) == left
                    assert emit_physical(base, plant.reset, slots_b) == right
                    witnesses[key] = {"packet": index + 1, "base": base, "reset": plant.reset,
                                      "bank": plant.bank, "candidate": label, "prefix_bank_legal": legal,
                                      "observed_glyph_pairs": list(zip(left, right)),
                                      "replayed_reader_pairs": list(zip(slots_a, slots_b))}
        for arm, strata in tallies.items():
            for stratum, counts in strata.items():
                first, joint = expected[menu][arm][stratum]
                assert sum(counts.values()) == first and counts["both_pass"] == joint
        totals[menu] = tallies
    return totals


def main():
    start_utc, start = utc(), perf_counter()
    lengths, trie, depths, runes = load_inputs()
    uniform = json.loads((RESULTS / "main.json").read_text(encoding="utf-8"))["rows"]
    local = json.loads((RESULTS / "neighbors.json").read_text(encoding="utf-8"))["rows"]
    rows = []
    witnesses = {}
    audit = Counter()
    for i, (rune, text) in enumerate(runes):
        plant = make_plant(i, lengths, trie, depths, rune, text)
        expectations = {menu: {} for menu in MENUS}
        for arm in ARMS:
            counts = uniform[i]["arms"][arm]["false"]
            expectations["uniform"][arm] = {"first": (counts["first"], counts["joint"]),
                                            "first_and_bank": (counts["first_and_bank"], counts["joint_and_bank"])}
            n = local[i]["arms"][arm]
            expectations["single_exchange"][arm] = {"first": (n["global_bank"]["first"], n["global_bank"]["joint"]),
                                                    "first_and_bank": (n["prefix_bank"]["first"], n["prefix_bank"]["joint"])}
        rows.append({"packet": i + 1, "counts": classify(i, plant, expectations, witnesses, audit)})
    summary = {menu: {arm: {stratum: dict(sum((Counter(row["counts"][menu][arm][stratum]) for row in rows), Counter()))
                           for stratum in ("first", "first_and_bank")} for arm in ARMS} for menu in MENUS}
    dump("components.json", {"utc_start": start_utc, "utc_end": utc(), "elapsed_seconds": perf_counter() - start,
                              "summary": summary, "audit": audit, "rows": rows, "witnesses": witnesses})
    print(json.dumps({"summary": summary, "audit": audit}, indent=2))


if __name__ == "__main__":
    main()
