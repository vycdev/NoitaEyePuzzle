"""Verify exact masking, relation classes and rejected candidates site by site."""

from __future__ import annotations

import itertools
import json
import random
from collections import Counter, defaultdict
from time import perf_counter

from joins import NAMES, RESULTS, WIDTHS, Window, canonical_signature, geometry
from joins import prepare, support, write_receipt
from replay import physical_replay
from run_screen import NULL_SEED, Shuffler, checked_scan
from shorter import SHORT_WIDTHS


def oracle(packet, panels, widths):
    sites = {}
    relation_classes = defaultdict(list)
    repeat_windows = Counter()
    canonical_names = {}
    for number, (row, panel) in enumerate(zip(packet, panels)):
        for width in widths:
            for start in range(len(panel.path) - width + 1):
                selected = panel.path[start:start + width]
                if set(selected).intersection(panel.masked):
                    continue
                window = Window(number, start, width)
                labels = [row[index] for index in selected]
                joined = tuple(cut - start for cut in panel.cuts if 0 < cut - start < width)
                sites[window] = joined
                equal = tuple((i, j) for i, j in itertools.combinations(range(width), 2)
                              if labels[i] == labels[j])
                crossings = [(cut, len({labels[i] for i, j in equal if i < cut <= j}))
                             for cut in joined]
                retained = tuple((cut, n) for cut, n in crossings if n >= 2)
                names, spans, repeated = canonical_signature(labels)
                assert repeated == len({labels[i] for i, _ in equal})
                assert retained == support(spans, joined)
                relation = width, equal
                assert names == canonical_names.setdefault(relation, names)
                if repeated >= 2:
                    repeat_windows[width] += 1
                    relation_classes[relation].append((window, retained))
    assert len(set(canonical_names.values())) == len(canonical_names)
    assert sites == geometry(panels, widths=widths)
    expected = {}
    for entries in relation_classes.values():
        for (a, a_retained), (b, b_retained) in itertools.combinations(entries, 2):
            if a.panel != b.panel:
                expected[a, b] = a_retained, b_retained
    result = checked_scan(packet, panels, sites, widths)
    assert result.pairs == expected
    assert result.repeated == tuple(repeat_windows[w] for w in widths)
    return {
        "widths": list(widths), "site_count": len(sites),
        "relation_classes": len(canonical_names), "repeat_bearing_sites": sum(repeat_windows.values()),
        "event_count": len(result.events),
        "matching_pairs": [
            {"starts": [(NAMES[w.panel], w.start, w.width) for w in pair],
             "all_cuts": [sites[w] for w in pair], "qualifying_cut_support": relation}
            for pair, relation in sorted(expected.items())
        ],
    }


def main():
    begun = perf_counter()
    panels, raw, _, hashes = prepare()
    physical_replay(raw, panels)
    packet = tuple(p.framed for p in panels)
    data = {"input_sha256": hashes, "primary": oracle(packet, panels, WIDTHS),
            "shorter": oracle(packet, panels, SHORT_WIDTHS)}
    original = json.loads((RESULTS / "screen.json").read_text())
    with_candidates = {i: row["matched_pairs"] for i, row in enumerate(original["null"]["replicates"])
                       if row["matched_pairs"]}
    rng = random.Random(NULL_SEED)
    shuffler = Shuffler(panels)
    reviewed = []
    for i in range(len(original["null"]["replicates"])):
        null, tries = shuffler.sample(rng)
        assert list(tries) == original["null"]["replicates"][i]["attempts"]
        if i in with_candidates:
            details = oracle(null, panels, WIDTHS)
            assert len(details["matching_pairs"]) == with_candidates[i]
            reviewed.append({"draw": i + 1, **details})
    data["nulls_with_candidate_pairs"] = reviewed
    write_receipt("site_oracle.json", data)
    print(json.dumps(data, sort_keys=True))
    print(f"wall_seconds={perf_counter() - begun:.4f}")


if __name__ == "__main__":
    main()
