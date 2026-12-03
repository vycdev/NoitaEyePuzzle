"""Integrate class identifiability over every legal local edit draw."""

import argparse
import random
import time
from collections import Counter, defaultdict
from fractions import Fraction

from design import (ARMS, BOUNDARY, OBSERVED, RESULTS, TYPES, WORK,
                    apply, candidates, load, no_doubles, operations, record, save, tagged, utc)
from unknown_replay import ENCRYPT, MATERIALIZE, MENU

STAGES = ("AB", "C16", "C24")
BITS = {label: 1 << index for index, label in enumerate(ARMS)}


def chart_idents(prefix):
    fixed = {}
    for i, symbol in enumerate(prefix):
        fixed.setdefault(symbol, i)
    return fixed


def local_signature(edited, anchors, offset):
    extra = {}
    key = bytearray()
    for i, symbol in enumerate(edited, offset):
        known = anchors.get(symbol)
        key.append(known if known is not None else extra.setdefault(symbol, i))
    return bytes(key)


def plain_signature(symbols):
    first = {}
    return bytes(first.setdefault(x, i) for i, x in enumerate(symbols))


def equivalence_groups(text, alphabet, independent, rng):
    size = BOUNDARY + OBSERVED
    legal = {}
    groups = {stage: defaultdict(int) for stage in STAGES}
    if independent:
        names = [(x, phase) for x in alphabet for phase in range(3)]
        table = dict(zip(names, rng.sample(range(len(names)), len(names))))
        clean = ENCRYPT(text, table)
        menu = MENU(text, alphabet)
        encode = lambda variant: ENCRYPT(variant, table)
        signatures = lambda obs: (plain_signature(obs), plain_signature(clean[:size] + obs),
                                  plain_signature(clean + obs))
    else:
        clean = tagged(text)
        prefixes = (clean[:BOUNDARY], clean[:size], clean)
        anchors = [chart_idents(prefix) for prefix in prefixes]
        menu = candidates(text, alphabet)
        encode = tagged
        signatures = lambda obs: tuple(local_signature(obs[BOUNDARY:], anchor, len(prefix))
                                       for prefix, anchor in zip(prefixes, anchors))

    for variant, kind in menu.items():
        symbols = encode(variant)
        if not no_doubles(symbols):
            continue
        assert len(symbols) >= size
        keys = signatures(symbols[:size])
        for stage, key in zip(STAGES, keys):
            groups[stage][key] |= BITS[kind]
        legal[variant] = keys
    return legal, groups, len(menu)


def single_candidates(text, alphabet, site, kind, independent):
    if not independent:
        for operation, letter, _ in operations(text[BOUNDARY + site], alphabet):
            if operation == kind:
                yield apply(text, [(site, kind, letter)])
    elif kind == "deletion":
        yield MATERIALIZE(text, [(site, kind, None)])
    else:
        for letter in alphabet:
            if kind == "insertion" or letter != text[BOUNDARY + site]:
                yield MATERIALIZE(text, [(site, kind, letter)])


def evaluate(text, alphabet, selected, cohort, independent, rng):
    legal, groups, menu_size = equivalence_groups(text, alphabet, independent, rng)
    counts = {}
    for kind in TYPES:
        counts[kind] = {}
        for site in range(4):
            options = [legal[variant] for variant in single_candidates(text, alphabet, site, kind, independent)
                       if variant in legal]
            row = [[sum(groups[stage][keys[i]] == BITS[kind] for keys in options), len(options)]
                   for i, stage in enumerate(STAGES)]
            counts[kind][site] = row
        assert counts[kind][selected[kind]][0][1]

    for answer, packet, sealed in cohort:
        variant = MATERIALIZE(text, answer["edits"]) if independent else apply(text, answer["edits"])
        assert variant in legal
        stored_keys = legal[variant]
        for idx, stage in enumerate(STAGES):
            classes = groups[stage][stored_keys[idx]]
            prediction = next((name for name, mask in BITS.items() if mask == classes), None)
            assert prediction == sealed["calls"][stage]["call"]
        if independent:
            _, b, c = packet["observed"]
            actual = (plain_signature(b), plain_signature(c[:BOUNDARY + OBSERVED] + b),
                      plain_signature(c + b))
            assert actual == stored_keys
    return counts, menu_size, len(legal), tuple(len(groups[stage]) for stage in STAGES)


def rates(counts, fixed):
    rows = {}
    for kind, by_site in counts.items():
        row = {}
        for i, stage in enumerate(STAGES):
            chosen = Fraction(*by_site[fixed[kind]][i])
            options = [Fraction(*site[i]) for site in by_site.values() if site[i][1]]
            uniform = sum(options, Fraction(0)) / len(options)
            row[stage] = {"assigned": [chosen.numerator, chosen.denominator],
                          "uniform": [uniform.numerator, uniform.denominator]}
        rows[kind] = row
    return rows


def load_block(block):
    if block == 0:
        manifest = load(RESULTS / "inputs.json")
        seal = load(RESULTS / "seal.json")
        paths = {name: WORK / f"{name}.json" for name in ("packets", "edits", "calls")}
        expected = {"packets": manifest["packets"], "edits": manifest["edit_manifest"],
                    "calls": seal["predictions"]}
    else:
        manifest = load(RESULTS / "replication_inputs.json")["blocks"][str(block)]
        seal = load(RESULTS / f"replication_{block}_seal.json")
        paths = {name: WORK / f"rep{block}_{name}.json" for name in ("packets", "edits")}
        paths["calls"] = WORK / f"rep{block}_known_calls.json"
        expected = {"packets": manifest["packets"], "edits": manifest["edit_manifest"],
                    "calls": seal["known_calls"]}
    for name in paths:
        assert record(paths[name]) == expected[name]
    return (load(paths[name]) for name in ("packets", "edits", "calls"))


def main(block):
    utc_begin, clock = utc(), time.perf_counter()
    packets, truth, sealed = load_block(block)
    cohorts = defaultdict(list)
    for ident, packet in packets.items():
        row = truth[ident]
        key = row["language"], row["density"], row["source"]["rune"], row["source"]["offset"]
        cohorts[key].append((row, packet, sealed[ident]))
    assert len(cohorts) == 32
    rng = random.Random(1611101 + block)
    audit = Counter()
    results = []
    for key, cohort in cohorts.items():
        known = cohort[0][1]
        fixed = {row["arm"]: row["edits"][0][0] for row, _, _ in cohort if row["arm"] in TYPES}
        assert len(fixed) == 3 and {row["arm"] for row, _, _ in cohort} == set(ARMS)
        args = known["intact"], known["alphabet"], fixed, cohort
        result = evaluate(*args, False, rng)
        independent = evaluate(*args, True, rng)
        assert result == independent
        counts, variants, legal, part_sizes = result
        results.append({"tract": key, "assigned_sites": fixed, "per_site_counts": counts,
                        "rates": rates(counts, fixed), "legal_distinct_variants": legal,
                        "partitions": dict(zip(STAGES, part_sizes))})
        audit["tracts"] += 1
        audit["distinct_variants"] += variants
        audit["legal_variants"] += legal
        audit["actual_packets_replayed"] += len(cohort)
        audit["site_and_stage_counts"] += len(TYPES) * 4 * len(STAGES)
    out = {"cases": results, "audits": audit, "start_utc": utc_begin, "end_utc": utc(),
           "seconds": time.perf_counter() - clock}
    save(RESULTS / f"census_{block}.json", out)
    print({"block": block, "audits": audit, "seconds": out["seconds"]})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("block", type=int, choices=range(5))
    main(parser.parse_args().block)
