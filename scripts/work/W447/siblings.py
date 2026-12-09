"""Intersect three independently observed pairs at one shared branch."""

import json
from collections import Counter
from statistics import median
from time import perf_counter

from guards import count_pairs, rule_table
from model import emit_physical, inverse, read_trace, utc
from mutations import FRAMINGS, MENUS
from neighbors import neighborhood
from orbits import absolute_guards, iterate_zero
from screen import FIRST_WIDTH, RESULTS, candidates, dump, load_inputs, make_plant

PANELS = (4, 6, 7, 8)


def build_wires(plant, readers, framing, width, change=None):
    raw = int(framing == "raw")
    end = FIRST_WIDTH + 1 + width
    words = [readers[p][1:end + 1] for p in PANELS]
    assert words[1] == words[2] == words[3]
    assert words[0][:FIRST_WIDTH] == words[1][:FIRST_WIDTH]
    assert words[0][FIRST_WIDTH] != words[1][FIRST_WIDTH]
    assert words[0][FIRST_WIDTH + 1:] == words[1][FIRST_WIDTH + 1:]
    if change:
        clock, reader = change
        for word in words[1:]:
            assert word[clock] != reader
            word[clock] = reader
    return [emit_physical(plant.base, plant.reset, readers[p][:raw] + word) for p, word in zip(PANELS, words)]


def freeze_intersections(tables):
    joint = tables[0].copy()
    totals = [count_pairs(joint)]
    for next_pair in tables[1:]:
        joint = {guard: mask & next_pair.get(guard, 0) for guard, mask in joint.items()}
        totals.append(count_pairs(joint))
    return totals


def indicators(tables, signature):
    head, branch = signature
    first, second, third = [bool(table.get(head, 0) & (1 << branch)) for table in tables]
    return first, first and second, first and second and third


def trace_packets(plant, base, back_reset, wires, framing, expected):
    raw = int(framing == "raw")
    branch = raw + FIRST_WIDTH
    back_base = inverse(base)
    traces = [read_trace(back_base, back_reset, wire) for wire in wires]
    direct = []
    for right in traces[1:]:
        left = traces[0]
        commons = [a == b for a, b in zip(left, right)]
        matched = ((raw == 0 or not commons[0]) and all(commons[raw:branch])
                   and not commons[branch] and all(commons[branch + 1:]))
        direct.append(matched)
    assert expected == (direct[0], all(direct[:2]), all(direct))
    return traces


def verify_wire(plant, base, wires, traces):
    for wire, readers in zip(wires, traces):
        assert emit_physical(base, plant.reset, readers) == wire


def allowed(readers, bank):
    return all(r in bank for word in readers for r in word)


def calculate(plant, readers, index, framing, difficult, witnesses, audit):
    width = min(10, plant.source["second_width"])
    raw = int(framing == "raw")
    bank = set(plant.bank)
    back_reset = inverse(plant.reset)
    wires = build_wires(plant, readers, framing, width)
    if raw:
        assert wires == [plant.raw_true[p][:len(wires[0])] for p in PANELS]
    else:
        assert wires[1] == wires[2] == wires[3]
    n = len(plant.base)
    tables = [rule_table(wires[0], right, raw, n)[0] for right in wires[1:]]
    intersection_sizes = freeze_intersections(tables)
    menus = {"uniform": list(candidates(plant, index)),
             "single_exchange": [b for _, _, b in neighborhood(plant.base) if b.index(0) not in bank]}
    summary = {}
    saved = {}
    for menu, bases in menus.items():
        counts = Counter()
        saved[menu] = []
        for j, candidate in enumerate(bases):
            left = wires[0][:raw + FIRST_WIDTH + 1]
            guards = absolute_guards(plant.reset, left, iterate_zero(candidate))
            signature = (guards[0] if raw else None, guards[-1])
            passed = indicators(tables, signature)
            traces = trace_packets(plant, candidate, back_reset, wires, framing, passed)
            legal = allowed(traces, bank)
            if legal or passed[0] != passed[2]:
                verify_wire(plant, candidate, wires, traces)
                audit["full_four_prefix_reencodings"] += 1
            audit["positive_star_decisions_traced"] += 1
            if menu == "uniform" and j == 0:
                assert legal and all(passed)
                continue
            saved[menu].append((candidate, signature))
            counts["four_prefix_bank_menu"] += legal
            for k, keep in enumerate(passed, 1):
                counts[f"pairs_{k}"] += keep
                counts[f"pairs_{k}_and_four_prefix_bank"] += keep and legal
            name = f"{framing}_{menu}_additional_pair_rejection"
            if legal and passed[0] and not passed[2] and name not in witnesses:
                witnesses[name] = {"packet": index + 1, "base": candidate, "reset": plant.reset,
                                   "bank": plant.bank, "same_guard_signature": signature,
                                   "wire_prefixes": wires, "reader_prefixes": traces, "passes": passed}
        summary[menu] = counts
    mutations = Counter()
    for clock, replacement, _ in difficult:
        if clock >= FIRST_WIDTH + 1 + width:
            continue
        changed = build_wires(plant, readers, framing, width, (clock, replacement))
        changed_tables = [rule_table(changed[0], right, raw, n)[0] for right in changed[1:]]
        mutations["short_crib_variant_count"] += 1
        for menu in MENUS:
            one_legal = three_guard = three_legal = 0
            for candidate, signature in saved[menu]:
                passed = indicators(changed_tables, signature)
                if not passed[0]:
                    continue
                traces = trace_packets(plant, candidate, back_reset, changed, framing, passed)
                if not allowed(traces[:2], bank):
                    continue
                one_legal += 1
                three_guard += passed[2]
                three_legal += passed[2] and allowed(traces, bank)
                verify_wire(plant, candidate, changed, traces)
                audit["mutated_pair_legal_star_replays"] += 1
                name = f"{framing}_{menu}_mutation_star_escape"
                if passed[2] and allowed(traces, bank) and name not in witnesses:
                    witnesses[name] = {"packet": index + 1, "mutation": [clock, replacement],
                                       "base": candidate, "reset": plant.reset, "bank": plant.bank,
                                       "guard_signature": signature, "wire_prefixes": changed,
                                       "reader_prefixes": traces, "passes": passed}
            mutations[f"{menu}_one_pair_legal"] += one_legal
            mutations[f"{menu}_three_pairs_guard"] += three_guard
            mutations[f"{menu}_three_pairs_legal"] += three_legal
            mutations[f"{menu}_variants_one_pair_legal"] += one_legal > 0
            mutations[f"{menu}_variants_three_pairs_legal"] += three_legal > 0
    return {"width": width, "guard_intersection_sizes": intersection_sizes, "positive": summary,
            "one_character_escapes": mutations}


def main():
    start_utc, start = utc(), perf_counter()
    lengths, trie, depths, runes = load_inputs()
    harder = json.loads((RESULTS / "mutations.json").read_text(encoding="utf-8"))["rows"]
    rows = []
    witnesses = {}
    audit = Counter()
    for i, (rune, text) in enumerate(runes):
        plant = make_plant(i, lengths, trie, depths, rune, text)
        ground_truth = [read_trace(inverse(plant.base), inverse(plant.reset), wire[:21]) for wire in plant.raw_true]
        trial = {framing: calculate(plant, ground_truth, i, framing,
                                    harder[i]["variants_with_bank_escapes"][framing], witnesses, audit)
                 for framing in FRAMINGS}
        stats = trial["raw"]["positive"]["single_exchange"]
        print(f"Packet {i + 1:02d}: raw local legal one/three pairs "
              f"{stats['pairs_1_and_four_prefix_bank']}/{stats['pairs_3_and_four_prefix_bank']}", flush=True)
        rows.append({"packet": i + 1, "arms": trial})
    positive = {}
    mutations = {}
    for framing in FRAMINGS:
        records = [row["arms"][framing] for row in rows]
        positive[framing] = {}
        for menu in MENUS:
            counts = [record["positive"][menu] for record in records]
            positive[framing][menu] = {"totals": sum(counts, Counter()),
                                       "medians": {key: median(c[key] for c in counts) for key in counts[0]}}
        mutations[framing] = sum((record["one_character_escapes"] for record in records), Counter())
    dump("siblings.json", {"utc_start": start_utc, "utc_end": utc(), "elapsed_seconds": perf_counter() - start,
                           "positive": positive, "mutations": mutations, "audit": audit, "rows": rows,
                           "witnesses": witnesses})
    print(json.dumps({"positive": positive, "mutations": mutations, "audit": audit}, indent=2))


if __name__ == "__main__":
    main()
