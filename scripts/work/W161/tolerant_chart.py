"""Fit boundary edits while explicitly allowing one shared-chart transposition."""

import time
from collections import Counter, defaultdict
from itertools import combinations

from census import load_block
from chart_controls import contradicts, partial, survives_by_partition
from design import ARMS, BOUNDARY, OBSERVED, RESULTS, TYPES, load, save, tagged, utc
from unknown_replay import ENCRYPT

LAWS = {"fixed_core": BOUNDARY, "fixed_16": BOUNDARY + OBSERVED}


def repair(mapping, clean, permitted):
    bad = [name for name, glyph in clean.items() if contradicts(mapping, (name, glyph))]
    if not bad:
        return ()
    if len(bad) > 2 or any(name not in permitted for name in bad):
        return None
    x = bad[0]
    possibilities = bad[1:] if len(bad) == 2 else sorted(permitted - {x})
    for y in possibilities:
        if x in clean and contradicts(mapping, (y, clean[x])):
            continue
        if y in clean and contradicts(mapping, (x, clean[y])):
            continue
        return x, y
    return None


def relink(clean, swap):
    if swap:
        x, y = swap
        changes = {x: y, y: x}
        return [(changes.get(name, name), glyph) for name, glyph in clean.items()]
    return list(clean.items())


def candidates(stored, b):
    out = []
    for kind, variant in stored["calls"]["AB"]["survivors"]:
        links = list(zip(tagged(variant), b))
        out.append((kind, variant, links, partial(links)))
    return out


def witness(text, variant, b, c, alphabet, clean, links, exchange):
    chart_b, _ = partial(links + relink(clean, exchange))
    available = {(letter, p) for letter in alphabet for p in range(3)}
    chart_b.update(zip(sorted(available - set(chart_b)),
                       sorted(set(range(len(available))) - set(chart_b.values()))))
    chart_c = dict(relink(chart_b, exchange))
    assert ENCRYPT(variant, chart_b)[:len(b)] == b
    assert ENCRYPT(text, chart_c) == c


def collective(pool, clean, permitted):
    accepted = []
    for kind, variant, links, mapping in pool:
        swap = repair(mapping, clean, permitted)
        if swap is not None:
            accepted.append((kind, variant, links, swap))
    return accepted


def compare_brute(pool, clean, permitted, selected):
    possible = [relink(clean, pair) for pair in ((), *combinations(sorted(permitted), 2))]
    direct = {(k, v) for k, v, links, _ in pool
              if any(survives_by_partition(links + observation) for observation in possible)}
    assert direct == {(k, v) for k, v, _, _ in selected}
    return len(pool) * len(possible)


def clean_controls(main_cases):
    totals = defaultdict(Counter)
    sample = {}
    for ident, text, alphabet, b, pool, actual_chart in main_cases:
        true_row, = [row for row in pool if row[0] == "none"]
        kinds = tagged(text)
        clean = dict(zip(kinds, ENCRYPT(text, actual_chart)))
        for label, cutoff in LAWS.items():
            permitted = set(actual_chart) - set(kinds[:cutoff])
            counts = totals[label]
            for x, y in combinations(sorted(permitted), 2):
                if x not in clean and y not in clean:
                    continue
                counterfactual = actual_chart | {x: actual_chart[y], y: actual_chart[x]}
                c = ENCRYPT(text, counterfactual)
                observation = dict(zip(kinds, c))
                exactly_shared = {kind for kind, _, links, _ in pool
                                  if survives_by_partition(links + list(observation.items()))}
                accepted = collective(pool, observation, permitted)
                classes = {kind for kind, _, _, _ in accepted}
                assert "none" in classes and any(k == "none" and v == text for k, v, _, _ in accepted)
                counts["changed"] += 1
                counts["clean"] += classes == {"none"}
                counts["abstained"] += len(classes) > 1
                wrong = len(exactly_shared) == 1 and next(iter(exactly_shared)) in TYPES
                if wrong:
                    counts["prior_false_one_edit"] += 1
                    counts["prior_false_now_abstained"] += len(classes) > 1
                    assert len(classes) > 1
                    # Check the clean explanation by both the new selected
                    # model and the original planted transposition.
                    repair_one = repair(true_row[3], observation, permitted)
                    assert repair_one is not None
                    for pair in (repair_one, (x, y)):
                        witness(text, text, b, c, alphabet, observation, true_row[2], pair)
                    sample.setdefault(label, {"packet": ident, "swapped_types": [x, y],
                                              "exact_assumption_type": next(iter(exactly_shared)),
                                              "union_types": sorted(classes)})
    return totals, sample


def main():
    utc_begin, clock = utc(), time.perf_counter()
    tallies = defaultdict(Counter)
    audit = Counter()
    brutes = set()
    control_packets = []
    for block in range(5):
        packets, truth, sealed = load_block(block)
        for ident, packet in packets.items():
            answer = truth[ident]
            text, alphabet = packet["intact"], packet["alphabet"]
            _, b, c = packet["observed"]
            actual = {(x, phase): glyph for x, phase, glyph in answer["charts"][1]}
            arm = answer["arm"]
            kinds = tagged(text)
            pool = candidates(sealed[ident], b)
            observed = dict(zip(kinds, c))
            verify = block == 0 and (answer["language"], arm) not in brutes
            if verify:
                brutes.add((answer["language"], arm))
            if block == 0 and arm == "none":
                control_packets.append((ident, text, alphabet, b, pool, actual))
            for law, cutoff in LAWS.items():
                permitted = set(actual) - set(kinds[:cutoff])
                selection = collective(pool, observed, permitted)
                labels = {kind for kind, _, _, _ in selection}
                label = next(iter(labels)) if len(labels) == 1 else None
                assert arm in labels
                if verify:
                    audit["direct_brute_chart_candidate_pairs"] += compare_brute(
                        pool, observed, permitted, selection)
                for _, variant, links, swap in selection:
                    witness(text, variant, b, c, alphabet, observed, links, swap)
                group = tallies[block, law, arm]
                group["packets"] += 1
                group["correct"] += label == arm
                group["wrong_one_edit"] += label in TYPES and label != arm
                group["ambiguous"] += label is None
                group["baseline_C24_correct"] += sealed[ident]["calls"]["C24"]["call"] == arm
                group["baseline_AB_correct"] += sealed[ident]["calls"]["AB"]["call"] == arm
                audit["surviving_sources_replayed"] += len(selection)
    controls, examples = clean_controls(control_packets)
    original_controls = load(RESULTS / "single_swap.json")["tallies"]
    for law, short_name in (("fixed_core", "fix_core"), ("fixed_16", "fix_16")):
        assert controls[law]["prior_false_one_edit"] == original_controls[short_name]["none"]["false_one_edit"]
        assert controls[law]["changed"] == original_controls[short_name]["none"]["visible"]
    report = {}
    for block in range(5):
        report[block] = {law: {arm: tallies[block, law, arm] for arm in ARMS} for law in LAWS}
    out = {"tallies": report, "exact_copy_controls": controls, "control_examples": examples,
           "audits": audit, "start_utc": utc_begin, "end_utc": utc(),
           "seconds": time.perf_counter() - clock}
    save(RESULTS / "tolerant_chart.json", out)
    print({"exact_copy_controls": controls, "audit": audit, "seconds": out["seconds"]})


if __name__ == "__main__":
    main()
