"""Independently replay the retained synthetic power scores and seal closeout."""

from collections import Counter
from math import sqrt

from br2061_grade import literal
from ft1578_runtime import ROOT, environment, pin, read, verify, write
from tq2094_build import build
from tq2094_data import dimensions, fixed_geometry, linked_sites, scramble, shuffled_ties
from tq2094_run import (ARCHIVED, BUILD, OUT, POWER, WEIGHT, WORK, archive_sheet,
                        report, run_reader, start_stage, total_cpu)


def ranks(values):
    freq = Counter(values)
    first = 1
    average = {}
    for value, count in sorted(freq.items()):
        average[value] = first + (count - 1) / 2
        first += count
    return [average[x] for x in values]


def rank_correlation(x, y):
    middle = (len(x) + 1) / 2
    a, b = ([r - middle for r in ranks(values)] for values in (x, y))
    return sum(s * t for s, t in zip(a, b, strict=True)) / sqrt(sum(s * s for s in a) * sum(t * t for t in b))


def audit_power(receipt, remaining):
    draws = read(ROOT / verify(receipt["power_draws"])["path"])
    saved_shuffles = read(ROOT / verify(receipt["power_shuffles"])["path"])
    checked, correlations = 0, 0
    for tag in (*WEIGHT, *POWER):
        remaining()
        sheet, _ = archive_sheet(tag)
        glyphs, truth, move, site = dimensions(sheet)
        edges = [tuple(edge) for edge in read(WORK / f"ties-{tag}.json")["ties"]]
        projected = fixed_geometry(glyphs)
        groups = dict(T=edges, fixed=projected,
                      shuffled=[tuple(edge) for edge in saved_shuffles[tag]],
                      fixed_shuffled=shuffled_ties(glyphs, projected, tag, "fixed"))
        assert groups["shuffled"] == shuffled_ties(glyphs, edges, tag, "detected")
        for ties, control in ((edges, groups["shuffled"]), (projected, groups["fixed_shuffled"])):
            assert set(ties).isdisjoint(control) and len(control) == len(set(control))
            assert Counter(t - s for _, s, _, t in ties) == Counter(t - s for _, s, _, t in control)
        for row in draws[tag]:
            count, sample = row["wrong"], row["draw"]
            deck = scramble(truth, count, "power", tag, count, sample)
            score, _, paths = literal(glyphs, deck, move, site)
            assert score == row["S"]
            for field, pairs in groups.items():
                assert row[field] == linked_sites(paths, pairs)
            for field in row.keys() - {"wrong", "draw", "S", *groups}:
                weight = receipt["tied_weight"] if field in ("weighted", "weighted_shuffle") else int(field[-1])
                term = row["shuffled"] if field == "weighted_shuffle" else row["T"]
                assert row[field] == score + weight * term
            checked += 1
        if tag not in POWER:
            continue
        for name, doses in (("primary", (48, 64)), ("extended", (48, 64, 83))):
            rows = [row for row in draws[tag] if row["wrong"] in doses]
            for field, value in receipt["sheets"][tag][name].items():
                assert abs(rank_correlation([r["wrong"] for r in rows], [r[field] for r in rows]) - value) < 1e-12
                correlations += 1
    return dict(decks=checked, literal_terms=checked * 5, correlations=correlations)


def main():
    environment(WORK / "tmp")
    remaining, deadline = start_stage("CLOSEOUT", 12600)
    before = total_cpu()
    intake = read(OUT / "STAGE0.json")
    power = read(OUT / "STAGE1.json")
    assert intake["status"] == "PASS" and power["status"] == "POWER_FAIL"
    replay = audit_power(power, remaining)

    before_rebuild = total_cpu()
    original = intake["builds"]
    rebuilt = build(BUILD, remaining)
    for name in ("exact_hashes", "tied", "tie_api"):
        assert rebuilt[name] == original[name]
    rebuild_cpu = round(total_cpu() - before_rebuild, 6)

    # No repair search: the known deck already has score zero on verified copies.
    sheet, _ = archive_sheet(WEIGHT[0])
    glyphs, deck, move, site = dimensions(sheet)
    ties = fixed_geometry(glyphs)
    from tq2094_data import flat_pairs
    links = flat_pairs(glyphs, ties)
    rows = [[2, 1, 2094, 0.03, deadline], deck, *([len(b), *b] for b in glyphs),
            [site, 0], move, ["K", 24], [power["tied_weight"], len(links)], *links]
    known = run_reader("tie-roundtrip", "tq2094-v1", rows, remaining)
    header, final, labels, *_ = known["path"].read_text().splitlines()
    assert header.startswith("basin 0 score-zero 0 ")
    assert final.split()[:3] == ["final", "0", "1027"]
    assert list(map(int, labels.split()[1:])) == deck
    del known["path"]

    report("STAGE2", status="NOT_RUN", condition="Stage 1 power bar failed", started_sheets=0,
           reads=dict(A=None, B=None, C=None), stretch=None, cpu_s=0)
    report("P29", status="NOT_RUN", condition="Stage 2 did not open", generated_sheets=0, cpu_s=0)
    outputs = [*sorted(BUILD.iterdir()), *sorted((WORK / "search").iterdir()),
               *(WORK / f"ties-{tag}.json" for tag in ARCHIVED),
               *(WORK / name for name in ("power_draws.json", "power_controls.json"))]
    files = [pin(path) for path in outputs]
    write(OUT / "RETAINED.json", dict(files=files, bytes=sum(r["bytes"] for r in files),
                                     archived_sheets=[v["sheet"] for v in intake["sheets"].values()]))
    sources = sorted((ROOT / "scripts").glob("tq2094_*"))
    sources.extend(ROOT / f"scripts/{name}" for name in (
        "br2061_entry.hpp", "br2061_escape.hpp", "nd2059_descent.hpp",
        "em2064_score.cpp", "em2064_scorer.hpp", "em2064_bank.hpp",
        "wj1969_windows.py", "eg1279_detect.cpp", "fs1883_geometry.py", "wi2013_model.py",
        "wl2011_model.py", "ws2081_generator.py", "tz2034_model.py"))
    write(OUT / "FREEZE.json", dict(
        status="REPAIR_CLOSED_BY_POWER_GATE", code=list(map(pin, sources)),
        protocol=pin(OUT / "PROTOCOL.json"), selected_weight=pin(OUT / "WEIGHT.json"),
        builds=rebuilt, detector=intake["detector"], geometry=intake["geometry_pin"],
        sheet_manifest=pin(OUT / "RETAINED.json"),
        practice_generator=pin(ROOT / "results/tiesize_2034_20261128/FREEZE.json"),
        ledger_precursors=[1969, 1972, 2013, 2028, 2048, 2051, 2079, 2081]))
    report("CLOSEOUT", status="PASS", audit=replay, rebuild_cpu_s=rebuild_cpu,
           known_deck_packet=known, cpu_s=round(total_cpu() - before, 6), retained_bytes=sum(r["bytes"] for r in files))


if __name__ == "__main__":
    main()
