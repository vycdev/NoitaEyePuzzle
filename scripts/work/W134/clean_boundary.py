"""Synthetic census of clean intact discrimination at earlier train cuts."""

import json
import time
from collections import Counter
from itertools import product

from framing import passages
from paired_crib import MIN_PREDICTIONS, no_double, source_pair, write_receipt
from source_power import all_partitions, bind
from tag_power import anchors, classes_for, physical_encode


def anchored_outcome(aliases, cut, width):
    a, b = aliases
    train_stop = cut - 2
    upper = width - 2
    training = a[:train_stop] == b[:train_stop]
    coverage = [sum(i < cut for i in arm[train_stop:upper]) for arm in aliases]
    changed = [i + 2 for i in range(train_stop, upper) if a[i] != b[i] and max(a[i], b[i]) < cut] if training else []
    return training, coverage, changed


def replay(types, ciphertext, cut, width):
    audits = []
    for role, variant in enumerate("AB"):
        observations = ciphertext[role][variant][:width]
        reference = types[variant]
        rival = types["B" if variant == "A" else "A"]
        train = observations[2:cut]
        learned = bind(reference[2:cut], train)
        alternate = bind(rival[2:cut], train)
        assert learned is not None
        held = [i for i in range(cut, width) if reference[i] in learned]
        assert all(learned[reference[i]] == observations[i] for i in held)
        differences = [i for i in held if alternate is not None and rival[i] in alternate
                       and alternate[rival[i]] != observations[i]]
        if differences:
            assert bind(rival[2:width], observations[2:width]) is None
        audits.append((alternate is not None, len(held), differences))
    assert audits[0][0] == audits[1][0] and audits[0][2] == audits[1][2]
    return audits[0][0], [a[1] for a in audits], audits[0][2]


def main():
    start = time.monotonic()
    hashes = {}
    widths = sorted({row.width for row in passages(hashes) if row.width >= 27})
    cuts = tuple(range(3, 25))
    table_roster = [table for table in all_partitions(9) if max(table) <= 2]
    assert len(table_roster) == 3281
    sources = source_pair()
    domain = list(product(sorted(set("".join(sources.values()))), range(3)))
    charts = [{t: (offset + step * i) % 83 for i, t in enumerate(domain)}
              for offset, step in ((4, 2), (23, 5))]
    per_width = {width: Counter() for width in widths}
    all_widths = Counter()
    examples = {}
    checked = 0
    for table in table_roster:
        types = {v: classes_for(table, source) for v, source in sources.items()}
        aliases = [anchors(types[v]) for v in "AB"]
        clean = {width: all(no_double(t[:width]) for t in types.values()) for width in widths}
        enc = [{v: physical_encode(table, source, chart) for v, source in sources.items()} for chart in charts]
        for cut in cuts:
            count = 0
            diagnostics = {}
            for width in widths:
                outcome = anchored_outcome(aliases, cut, width)
                legal, coverage, changed = outcome
                accepted = clean[width] and legal and bool(changed) and min(coverage) >= MIN_PREDICTIONS
                if accepted or (cut == 24 and clean[width]):
                    assert outcome == replay(types, enc, cut, width)
                    assert all(no_double(leg[v][:width]) for leg in enc for v in "AB")
                    checked += 1
                if accepted:
                    count += 1
                    per_width[width][cut] += 1
                    diagnostics[width] = {"coverage": coverage, "changed_positions": changed}
            if count == len(widths):
                all_widths[cut] += 1
                if cut not in examples:
                    examples[cut] = {"table": table, "predictions": diagnostics,
                                     "both_charts_full_trigrams": enc}
    total = sum(all_widths.values())
    report = {"atlas_sha256": hashes, "canonical_tables": len(table_roster), "cuts": cuts, "widths": widths,
              "census_size": len(table_roster) * len(cuts) * len(widths),
              "independent_physical_cases": checked, "qualified_per_width_and_cut": per_width,
              "qualified_all_widths_per_cut": all_widths, "qualified_all_widths_total": total,
              "greatest_viable_cut": max(all_widths, default=None), "examples": examples,
              "eye_data_read": False, "runtime_seconds": round(time.monotonic() - start, 6)}
    write_receipt("clean_boundary.json", report)
    print(json.dumps({k: report[k] for k in ("census_size", "independent_physical_cases",
                                           "qualified_all_widths_per_cut", "greatest_viable_cut",
                                           "runtime_seconds")}))


if __name__ == "__main__":
    main()
