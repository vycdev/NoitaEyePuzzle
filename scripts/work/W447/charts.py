"""Grade the extra information in the complete known-letter partitions."""

import json
from collections import Counter
from statistics import median
from time import perf_counter

from model import emit_physical, inverse, probe, read_trace, utc, verify
from mutations import FRAMINGS, MENUS, mutate, setup
from neighbors import ARMS, neighborhood
from screen import FIRST_WIDTH, RESULTS, candidates, dump, evidence, load_inputs, make_plant


def canonical_partition(symbols):
    classes = {}
    return tuple(classes.setdefault(symbol, len(classes)) for symbol in symbols)


def fits_chart(expected, readers):
    assert len(expected) == len(readers)
    mapping = {}
    reversed_mapping = {}
    for symbol, reader in zip(expected, readers):
        if mapping.setdefault(symbol, reader) != reader or reversed_mapping.setdefault(reader, symbol) != symbol:
            return False
    return True


def stream(reads, head_count, end=None):
    return reads[0][head_count:end] + reads[1][head_count:end]


def chart_check(expected, expected_partition, actual):
    result = fits_chart(expected, actual)
    assert result == (canonical_partition(actual) == expected_partition)
    return result


def observed_expected(plant):
    expected = {}
    for arm in FRAMINGS:
        raw = int(arm == "raw")
        left, right = plant.arms[f"{arm}_true"]
        reads = probe(plant.base, plant.reset, left, right, raw, FIRST_WIDTH)[:2]
        first = stream(reads, raw, raw + FIRST_WIDTH)
        all_cells = stream(reads, raw)
        expected[arm] = first, all_cells, canonical_partition(first), canonical_partition(all_cells)
    return expected


def chart_candidates(index, plant, expected, witnesses, audit):
    nbank = set(plant.bank)
    back_reset = inverse(plant.reset)
    generating = {arm: probe(plant.base, plant.reset, *plant.arms[arm], int(arm.startswith("raw")), FIRST_WIDTH)[:2]
                  for arm in ARMS}
    bases = {"uniform": candidates(plant, index),
             "single_exchange": (base for _, _, base in neighborhood(plant.base) if base.index(0) not in nbank)}
    counts = {menu: {arm: Counter() for arm in ARMS} for menu in MENUS}
    for menu, values in bases.items():
        for j, candidate in enumerate(values):
            for arm in ARMS:
                framing = arm.split("_")[0]
                raw = int(framing == "raw")
                left, right = plant.arms[arm]
                scored = probe(candidate, plant.reset, left, right, raw, FIRST_WIDTH)
                first, joint, first_partition, joint_partition = expected[framing]
                chart_first = chart_check(first, first_partition, stream(scored, raw, raw + FIRST_WIDTH))
                chart_joint = chart_check(joint, joint_partition, stream(scored, raw))
                assert not chart_joint or chart_first and scored[5][2]
                assert not chart_first or scored[5][0]
                audit["partitions_compared"] += 2
                if menu == "uniform" and j == 0:
                    assert chart_first and chart_joint == arm.endswith("true")
                    audit["generating_chart_checks"] += 1
                    continue
                prefix_legal = all(r in nbank for r in scored[0] + scored[1])
                c = counts[menu][arm]
                c["pair_first"] += scored[5][0]
                c["pair_joint"] += scored[5][2]
                c["chart_first"] += chart_first
                c["chart_joint"] += chart_joint
                c["pair_legal_first"] += prefix_legal and scored[5][0]
                c["pair_legal_joint"] += prefix_legal and scored[5][2]
                c["chart_legal_first"] += prefix_legal and chart_first
                c["chart_legal_joint"] += prefix_legal and chart_joint
                if prefix_legal and chart_joint:
                    verify(candidate, inverse(candidate), plant.reset, back_reset, left, right, raw, FIRST_WIDTH, scored)
                    audit["legal_chart_survivors_replayed"] += 1
                    if arm not in witnesses and scored[:2] != generating[arm]:
                        snapshot = evidence(candidate, plant, arm, left, right, scored, [menu, j])
                        snapshot["expected_letter_partition"] = joint_partition
                        witnesses[arm] = snapshot
    return counts


def chart_mutations(index, plant, expected, old, guard_table, trie, depths, fixed_audit, witnesses):
    variants = old["variants_with_bank_escapes"]
    tally = {framing: Counter() for framing in FRAMINGS}
    if not any(variants.values()):
        return tally
    settings = setup(index, plant, guard_table)
    back_reset = inverse(plant.reset)
    back_base = inverse(plant.base)
    original = [read_trace(back_base, back_reset, wire[:27])[1:] for wire in plant.raw_true]
    for framing in FRAMINGS:
        raw = int(framing == "raw")
        left, right = plant.arms[f"{framing}_true"]
        _, _, projections, buckets = settings[framing]
        _, symbols, _, partition = expected[framing]
        head = read_trace(back_base, back_reset, right[:raw])
        for clock, replacement, expected_legal in variants[framing]:
            changed = mutate(original, trie, depths, clock, replacement)
            changed_wire = emit_physical(plant.base, plant.reset, head + changed[:len(left) - raw])
            signatures = projections[tuple(changed_wire[raw + FIRST_WIDTH + 1:])]
            for menu in MENUS:
                originally_passed = chart_passed = 0
                for signature in signatures:
                    for label, base in buckets[menu].get(signature, ()):
                        scored = probe(base, plant.reset, left, changed_wire, raw, FIRST_WIDTH)
                        if not all(r in plant.bank for r in scored[0] + scored[1]):
                            continue
                        originally_passed += 1
                        fixed_audit["mutated_legal_pair_survivors_regraded"] += 1
                        if chart_check(symbols, partition, stream(scored, raw)):
                            chart_passed += 1
                            verify(base, inverse(base), plant.reset, back_reset, left, changed_wire, raw, FIRST_WIDTH, scored)
                            witness_key = f"{framing}_mutation_chart_escape"
                            if witness_key not in witnesses:
                                snapshot = evidence(base, plant, framing, left, changed_wire, scored, [menu, label])
                                snapshot.update({"body_clock": clock, "replacement": replacement,
                                                 "expected_letter_partition": partition})
                                witnesses[witness_key] = snapshot
                assert originally_passed == expected_legal[menu]
                tally[framing][f"{menu}_pair_escapes"] += originally_passed
                tally[framing][f"{menu}_chart_escapes"] += chart_passed
                tally[framing][f"{menu}_chart_escape_variants"] += chart_passed > 0
    return tally


def main():
    start_utc, start = utc(), perf_counter()
    lengths, trie, depths, runes = load_inputs()
    mutations = json.loads((RESULTS / "mutations.json").read_text(encoding="utf-8"))["rows"]
    guards = json.loads((RESULTS / "guards.json").read_text(encoding="utf-8"))["rows"]
    neighbors = json.loads((RESULTS / "neighbors.json").read_text(encoding="utf-8"))["rows"]
    originals = json.loads((RESULTS / "main.json").read_text(encoding="utf-8"))["rows"]
    audit = Counter()
    witnesses = {}
    rows = []
    mutated_totals = {framing: Counter() for framing in FRAMINGS}
    for i, (rune, text) in enumerate(runes):
        plant = make_plant(i, lengths, trie, depths, rune, text)
        expected = observed_expected(plant)
        counts = chart_candidates(i, plant, expected, witnesses, audit)
        for arm in ARMS:
            m = originals[i]["arms"][arm]["false"]
            assert counts["uniform"][arm]["pair_joint"] == m["joint"]
            n = neighbors[i]["arms"][arm]["prefix_bank"]
            assert counts["single_exchange"][arm]["pair_legal_joint"] == n["joint"]
        changed = chart_mutations(i, plant, expected, mutations[i], guards[i]["arms"], trie, depths, audit, witnesses)
        for framing in FRAMINGS:
            mutated_totals[framing].update(changed[framing])
        rows.append({"packet": i + 1, "arms": counts, "one_character_escapes": changed})
        q = counts["single_exchange"]["raw_true"]
        print(f"Packet {i + 1:02d}: raw local legal pair/chart {q['pair_legal_joint']}/{q['chart_legal_joint']}", flush=True)
    summary = {}
    for menu in MENUS:
        summary[menu] = {}
        for arm in ARMS:
            records = [row["arms"][menu][arm] for row in rows]
            summary[menu][arm] = {"total": dict(sum(records, Counter())),
                                  "median": {key: median(r[key] for r in records) for key in records[0]}}
    dump("charts.json", {"utc_start": start_utc, "utc_end": utc(), "elapsed_seconds": perf_counter() - start,
                         "summary": summary, "audit": audit, "one_character_escapes": mutated_totals,
                         "rows": rows, "witnesses": witnesses})
    print(json.dumps({"summary": summary, "audit": audit, "one_character_escapes": mutated_totals}, indent=2))


if __name__ == "__main__":
    main()
