"""Measure the additional shared-chart observations needed by exact rivals."""

import random
import time
from collections import Counter

from chart_controls import contradicts, min_certificate, partial, survives_by_partition
from design import RESULTS, TYPES, WORK, load, read_book, record, save, tagged, utc
from unknown_replay import ENCRYPT


def reencrypt(text, survivor, alphabet, b, glyph_c):
    pairs = list(zip(tagged(survivor), b)) + list(zip(tagged(text), glyph_c))
    mapping, _ = partial(pairs)
    all_names = {(x, phase) for x in alphabet for phase in range(3)}
    remaining = sorted(all_names - set(mapping))
    labels = sorted(set(range(len(all_names))) - set(mapping.values()))
    completed = mapping | dict(zip(remaining, labels))
    assert ENCRYPT(text, completed) == glyph_c
    assert ENCRYPT(survivor, completed)[:len(b)] == b


def analyze(text, answer, packet, known, source, rng):
    _, b, c = packet["observed"]
    chart = {(x, phase): label for x, phase, label in answer["charts"][1]}
    prefix_len = len(text)
    assert source[:prefix_len] == text and ENCRYPT(text, chart) == c
    rivals = [(kind, variant) for kind, variant in known["calls"]["C24"]["survivors"]
              if kind != answer["arm"]]
    assert rivals
    c_pairs = list(zip(tagged(text), c))
    seen = {kind for kind, _ in c_pairs}
    unavailable = [(kind, chart[kind]) for kind in sorted(set(chart) - seen)]
    rival_pairs = [list(zip(tagged(variant), b)) for _, variant in rivals]
    rival_charts = [partial(pairs + c_pairs) for pairs in rival_pairs]
    masked = [{i for i, binding in enumerate(unavailable) if contradicts(model, binding)}
              for model in rival_charts]
    assert all(masked)
    selected, attempts = min_certificate(masked)
    needed = [unavailable[i] for i in selected] if selected is not None else None
    if needed is not None:
        assert all(not survives_by_partition(pairs + c_pairs + needed) for pairs in rival_pairs)
    true_b = [(kind, variant) for kind, variant in known["calls"]["C24"]["survivors"]
              if ENCRYPT(variant, chart)[:len(b)] == b]
    assert true_b and {kind for kind, _ in true_b} == {answer["arm"]}

    longer = ENCRYPT(source, chart)
    stop = next((i for i in range(prefix_len, len(longer)) if longer[i] == longer[i - 1]), len(longer))
    append = list(zip(tagged(source)[prefix_len:stop], longer[prefix_len:stop]))
    key_index = {name: index for index, (name, _) in enumerate(unavailable)}
    found = set()
    earliest = None
    for j, binding in enumerate(append, 1):
        if binding[0] in key_index:
            found.add(key_index[binding[0]])
        survived = [bool(mask & found) for mask in masked]
        direct = [not survives_by_partition(pairs + c_pairs + append[:j]) for pairs in rival_pairs]
        assert survived == direct
        if all(survived) and earliest is None:
            earliest = j
    remaining = [(kind, variant) for (kind, variant), mask in zip(rivals, masked) if not (mask & found)]
    for _, variant in remaining:
        reencrypt(source[:stop], variant, packet["alphabet"], b, longer[:stop])
    assert bool(remaining) == (earliest is None)
    reference = 0
    for _ in range(256):
        sample = set(rng.sample(range(len(unavailable)), len(found)))
        reference += all(mask & sample for mask in masked)
    return {
        "true_class": answer["arm"], "rivals_C24": len(rivals), "rivals_at_stop": len(remaining),
        "minimum_bindings": needed, "subset_attempts": attempts, "extra_legal_cells": len(append),
        "first_resolved_extra_cell": earliest, "new_distinct_bindings": len(found),
        "reference_resolved_of_256": reference, "stopped_by_double": stop < len(longer),
        "missing_tag_candidates": len(unavailable),
    }


def main():
    utc_begin, clock = utc(), time.perf_counter()
    assert load(RESULTS / "seal.json")["predictions"] == record(WORK / "calls.json")
    assert load(RESULTS / "inputs.json")["edit_manifest"] == record(WORK / "edits.json")
    books = {lang: read_book(lang, {})[0] for lang in ("EN", "FI")}
    packets, truth, known = (load(WORK / f"{n}.json") for n in ("packets", "edits", "calls"))
    rng = random.Random(1611001)
    cases, totals = {}, Counter()
    for ident, result in known.items():
        answer = truth[ident]
        if answer["arm"] not in TYPES or result["calls"]["C24"]["call"] is not None:
            continue
        tract = answer["source"]
        start = tract["offset"]
        source = books[answer["language"]][tract["rune"]][start:start + 58 + 256]
        row = analyze(packets[ident]["intact"], answer, packets[ident], result, source, rng)
        cases[ident] = row
        totals["natural_resolved"] += row["first_resolved_extra_cell"] is not None
        totals["reference_resolved"] += row["reference_resolved_of_256"]
        totals["reference_draws"] += 256
        totals["case_had_added_legal_cells"] += row["extra_legal_cells"] > 0
        totals["stopped_by_double"] += row["stopped_by_double"]
        if row["minimum_bindings"] is not None:
            totals[f"minimum_{len(row['minimum_bindings'])}_bindings"] += 1
        else:
            totals["minimum_capped"] += 1
    assert len(cases) == 18
    out = {"cases": cases, "tally": totals, "start_utc": utc_begin, "end_utc": utc(),
           "seconds": time.perf_counter() - clock}
    save(RESULTS / "extra_bindings.json", out)
    print({"tally": totals, "seconds": out["seconds"]})


if __name__ == "__main__":
    main()
