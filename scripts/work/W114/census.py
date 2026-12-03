"""Full later-half verse-start census for the frozen tagged-window geometry."""

import argparse
import json
import time
from collections import Counter, defaultdict

from conditioned import packed_indexes
from extend import (
    RESULTS, SETTINGS, SPANS, W012, Catalog, CleanCarriers, direct_types, encode,
    induced_bijection, inventory, strict_sources, tagged, verse_menu, windows_from,
)
from independent import DirectCarriers, equal_pairs


SINGLE_WINDOWS = ("old_left", "old_right", "long_left", "long_right")
GEOMETRIES = tuple(SETTINGS) + SINGLE_WINDOWS


def shifted_views(stream, displacement):
    return tuple(stream[span.start + (i % 2) * displacement:span.stop + (i % 2) * displacement]
                 for i, span in enumerate(SPANS))


def queries(glyphs, catalog, independent_views, other_glyphs):
    predicted = catalog.views(glyphs)
    observed = tuple(view.get(equal_pairs(glyph), set()) for view, glyph in zip(independent_views, other_glyphs))
    assert predicted == observed
    return ({name: predicted[a] & predicted[b] for name, (a, b) in SETTINGS.items()}
            | dict(zip(SINGLE_WINDOWS, predicted)))


def update(counts, results, row, by_rune):
    for name in GEOMETRIES:
        view = results[name]
        assert row.text in view
        counts[name]["truth_singleton"] += len(view) == 1
        counts[name]["ambiguous"] += len(view) > 1
        counts[name]["compatible_strings"] += len(view)
        counts[name]["new_truth_singleton_vs_old"] += len(results["old"]) > 1 and len(view) == 1
        withheld = view - {row.text}
        counts[name]["held_out_truth_false_singleton"] += len(withheld) == 1
        beyond = {text for text in withheld if by_rune[text] != {row.rune}}
        counts[name]["held_out_truth_and_rune_false_singleton"] += len(beyond) == 1


def audit_displaced(row, displaced, support, direct, alphabet):
    hosts = support.pair(row.text, row.text)
    assert hosts is not None and direct.feasible(row, row)
    slots = inventory(alphabet)
    labels = tuple(range(len(slots)))
    charts = (dict(zip(slots, labels)), dict(zip(slots, reversed(labels))))
    physical = tuple(encode(row, host.text, names) for host, names in zip(hosts, charts))
    reported = windows_from(physical, right_shift=1)
    selected = {}
    for name, (a, b) in SETTINGS.items():
        if len(displaced[name]) != 1:
            continue
        candidate = next(iter(displaced[name]))
        types = direct_types(candidate)
        elected = {i: induced_bijection(types[SPANS[i]], reported[i]) for i in (a, b)}
        assert all(matching is not None for matching in elected.values())
        selected[name] = candidate
    assert selected
    return {"truth": row.__dict__, "selections": selected, "relative_shift_right": 1,
            "carriers": [host.text for host in hosts], "glyphs": reported}


def edition(language, inputs):
    placements, alphabet = verse_menu(language, W012.CORPORA[language], inputs)
    catalog = Catalog(placements)
    by_rune = {text: {p.rune for p in rows} for text, rows in catalog.spots.items()}
    packed = packed_indexes(catalog)
    known = [row for row in placements if row.word == 0 and row.rune >= 26]
    strict = set(strict_sources(known))
    early = [row for row in placements if row.rune <= 25]
    support, direct = CleanCarriers(early), DirectCarriers(early)
    names = ("all", "clean", "strict", "strict_clean")
    census = {name: {geometry: Counter() for geometry in GEOMETRIES} for name in names}
    cohorts = Counter(dict.fromkeys(names, 0))
    shifts = {name: Counter(nonempty=0, singleton=0, truth_singleton=0) for name in SETTINGS}
    selected = []
    gain_examples = defaultdict(list)
    for row in known:
        stream = tagged(row.text)
        other = direct_types(row.text)
        read = queries(shifted_views(stream, 0), catalog, packed, shifted_views(other, 0))
        assert read["both"] == read["left"] == read["long_left"]
        clean = support.pair(row.text, row.text) is not None
        memberships = ["all"]
        if row in strict:
            memberships.append("strict")
        if clean:
            memberships.append("clean")
            if row in strict:
                memberships.append("strict_clean")
        for name in memberships:
            cohorts[name] += 1
            update(census[name], read, row, by_rune)
        if not clean:
            continue
        if len(read["old"]) > 1 and len(read["both"]) == 1 and len(gain_examples["resolved"]) < 8:
            gain_examples["resolved"].append({"truth": row.__dict__, "old": sorted(read["old"])[:8]})
        if len(read["both"]) > 1 and len(gain_examples["residual"]) < 8:
            gain_examples["residual"].append({"truth": row.__dict__, "both": sorted(read["both"])[:8]})
        displaced = queries(shifted_views(stream, 1), catalog, packed, shifted_views(other, 1))
        for name in SETTINGS:
            view = displaced[name]
            shifts[name]["nonempty"] += bool(view)
            shifts[name]["singleton"] += len(view) == 1
            shifts[name]["truth_singleton"] += len(view) == 1 and row.text in view
        if any(len(displaced[name]) == 1 for name in SETTINGS):
            selected.append(audit_displaced(row, displaced, support, direct, alphabet))
    total = census["clean"]["both"]["new_truth_singleton_vs_old"]
    return {"cohort_sizes": cohorts, "counts": census, "displaced_clean": shifts,
            "displaced_singleton_replays": selected, "examples": gain_examples,
            "dictionary_placements": len(placements), "dictionary_strings": len(catalog.spots),
            "meets_5pct_gain_rule": 20 * total >= cohorts["clean"],
            "independent_physical_view_queries": 4 * (len(known) + cohorts["clean"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    args = parser.parse_args()
    began, clock = W012.utc(), time.perf_counter()
    inputs = {}
    report = edition(args.language, inputs)
    report.update(start=began, finish=W012.utc(), seconds=time.perf_counter() - clock, inputs=inputs)
    path = RESULTS / f"census_{args.language}.json"
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(args.language, report["cohort_sizes"], report["counts"]["clean"]["both"],
          report["displaced_clean"], report["seconds"], flush=True)


if __name__ == "__main__":
    main()
