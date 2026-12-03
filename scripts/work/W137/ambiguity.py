"""Exhaust the substitution glyph menu and certify unchanged explanations."""

import time
from collections import Counter, defaultdict
from itertools import combinations
from runpy import run_path

from common import CORE, GENERATED, HERE, OUTER, RESULTS, WARM, load, no_doubles, record, save, utc
from score import classify

literal_encrypt = run_path(str(HERE / "replay.py"))["literal_encrypt"]


def chart_collision(clean, changed):
    """Return original type/observed glyph pairs inconsistent with a chart."""
    for (i, (x, y)), (j, (p, q)) in combinations(enumerate(zip(clean, changed)), 2):
        if (x == p) != (y == q):
            return [[i, x, y], [j, p, q]]
    return None


def main():
    started_utc, started = utc(), time.perf_counter()
    inputs, seal = (load(RESULTS / f"{name}.json") for name in ("inputs", "seal"))
    assert all(record(GENERATED / f"{name}.json") == inputs[name] for name in ("packets", "answers", "oracle"))
    assert record(GENERATED / "predictions.json") == seal["predictions"]
    packets, truth, oracle, predictions = [load(GENERATED / f"{name}.json")
                                           for name in ("packets", "answers", "oracle", "predictions")]
    counts = defaultdict(Counter)
    planted_ambiguities = []
    placements = {}
    checked = 0
    for ident, answer in truth.items():
        if answer["arm"] != "substitution":
            continue
        book, density, site = (answer[key] for key in ("language", "density", "site"))
        raw = answer["source"]["text"]
        second_chart = {(char, phase): glyph for char, phase, glyph in answer["charts"][1]}
        clean = literal_encrypt(raw, second_chart)
        glyph_site = WARM + CORE + site
        original_glyph = clean[glyph_site]
        forbidden = set(clean[glyph_site - 1:glyph_site + 2])
        first, observed = packets[ident]["bodies"]
        before, after = answer["second_carriers"]
        assert observed[:len(before) + glyph_site] == (before + clean)[:len(before) + glyph_site]
        tallies = counts[book, density]
        tallies["placements"] += 1
        per_site = Counter()
        for glyph in sorted(set(second_chart.values()) - forbidden):
            varied = clean.copy()
            varied[glyph_site] = glyph
            packet = {"starts": answer["starts"], "bodies": [first, before + varied + after]}
            assert no_doubles(packet["bodies"][1])
            tallies["legal_edits"] += 1
            per_site["legal_edits"] += 1
            for width in OUTER:
                stop = WARM + CORE + 8 + width
                between = clean[WARM:glyph_site] + clean[glyph_site + 1:stop]
                conflict = original_glyph in between or glyph in between
                scores = classify(packet, width)
                unchanged, = [r for r in scores["rows"] if r["kind"] == "none"]
                assert (unchanged["status"] in ("inner_conflict", "outer_conflict")) == conflict
                assert (scores["call"] == "substitution") == (conflict and oracle[ident][str(width)]["distinct"] >= 2)
                assert set(scores["types"]) <= {"substitution", "none"}
                tallies[f"calls_{width}"] += scores["call"] == "substitution"
                per_site[f"calls_{width}"] += scores["call"] == "substitution"
                checked += len(scores["rows"])
                if width != 16 or conflict:
                    continue
                exchange = {x: glyph if x == original_glyph else original_glyph if x == glyph else x
                            for x in second_chart.values()}
                alternative = {item: exchange[x] for item, x in second_chart.items()}
                assert set(alternative.values()) == set(second_chart.values())
                reproduced = before + literal_encrypt(raw, alternative) + after
                witness = chart_collision(clean, varied)
                exact = reproduced == packet["bodies"][1]
                assert exact == (witness is None)
                if witness:
                    assert witness[0][0] < WARM
                tallies["width16_unchanged_compatible"] += 1
                tallies["whole_source_equivalent"] += exact
                tallies["warmup_resolves"] += not exact
                per_site["width16_unchanged_compatible"] += 1
                per_site["whole_source_equivalent"] += exact
                if glyph == answer["edit_glyph"]:
                    assert observed == packet["bodies"][1]
                    assert predictions[ident]["16"]["types"] == ["none", "substitution"]
                    planted_ambiguities.append({
                        "id": ident, "replacement_glyph": glyph, "original_glyph": original_glyph,
                        "edit_physical_index": len(before) + glyph_site,
                        "whole_source_equivalent": exact, "inconsistent_source_cells": witness,
                    })
        placements[ident] = per_site
    assert len(planted_ambiguities) == sum(
        p["16"]["types"] == ["none", "substitution"] for ident, p in predictions.items()
        if truth[ident]["arm"] == "substitution")
    receipt = {
        "strata": {" ".join(key): value for key, value in counts.items()},
        "placements": placements, "planted_ambiguities": planted_ambiguities,
        "menu_candidate_checks": checked, "code": record(HERE / "ambiguity.py"),
        "start_utc": started_utc, "end_utc": utc(), "seconds": time.perf_counter() - started,
    }
    save(RESULTS / "ambiguity.json", receipt)
    print({k: receipt[k] for k in ("strata", "planted_ambiguities", "menu_candidate_checks", "seconds")})


if __name__ == "__main__":
    main()
