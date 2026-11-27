"""Check whether the precision-qualified trimmed core is jointly usable."""

from collections import Counter
from itertools import combinations

from cr1768_geometry import opening_edges
from es1884_build import committed_rows, cpu, event, write
from es1884_load import INDEX, OUT, ROOT, pin, read
from es1884_rebuild import Detectors, WINDOW_FIELDS, array, glyph_map, windows_by_id
from fs1883_geometry import trim


def audit():
    started = cpu()
    bundle = read(OUT / "EYE_SUPPLY.json")
    glyph_pin = bundle["header"]["receipts"]["glyphs"]
    raw = (ROOT / glyph_pin["path"]).read_bytes()
    assert pin(glyph_pin["path"], raw) == glyph_pin
    _, rows = committed_rows(raw)
    pairs = bundle["header"]["opening_pairs"]
    shapes = trim([tuple(w[k] for k in WINDOW_FIELDS) for w in bundle["windows"]])
    windows = windows_by_id(shapes)
    detectors = Detectors()
    clauses, calls = detectors.minimal_clauses(rows, windows, pairs)
    second, exhaustive_calls = detectors.minimal_clauses(rows, windows, pairs, prune=False)
    assert clauses == second and (10, 13) in clauses

    # When two synchronized copies abut, their constant relative charts
    # coincide at the intervening deck state. Two arrows then suffice.
    first, last = windows[10], windows[13]
    assert first["i"] == last["i"] and first["j"] == last["j"]
    assert first["s"] + first["n"] == last["s"] and first["t"] + first["n"] == last["t"]
    maps = [glyph_map(rows, w) for w in (first, last)]
    witnesses = []
    for direction in ("forward", "inverse"):
        a, b = maps if direction == "forward" else [{v: k for k, v in m.items()} for m in maps]
        for glyph in sorted(a.keys() & b.keys()):
            if a[glyph] != b[glyph]:
                offsets = []
                for w in (first, last):
                    side, start = ("i", "s") if direction == "forward" else ("j", "t")
                    n = next(k for k in range(w["n"]) if rows[w[side]][w[start]+k] == glyph)
                    offsets.append([[w["i"], w["s"] + n], [w["j"], w["t"] + n]])
                witnesses.append(dict(direction=direction, glyph=glyph, images=[a[glyph], b[glyph]],
                                      paired_cells=offsets))
    assert witnesses

    chart_values = array([x for row in rows for x in row])
    base = opening_edges(pairs)
    background = array([INDEX[tuple(c)] for e in base for c in e])
    edges = [r for r in bundle["constraints"] if r["class"] == "window"]

    def accepts(dropped):
        kept = [r for r in edges if r["id"] not in dropped]
        spans = array([v for r in kept for v in (*r["cells"][0], *r["cells"][1], 1)])
        return bool(detectors.survives(chart_values, spans, len(kept), background, len(base), None, 0))

    assert not accepts(set())
    one_release = [dict(record=r["id"], cells=r["cells"], windows=r["window_ids"])
                   for r in edges if accepts({r["id"]})]
    assert one_release
    data = dict(
        definition="Necessary chart consistency for shared body reset and fixed per-letter deck actions. An unchanged source letter on both decks applies the same right action.",
        glyphs=glyph_pin, trim=[9, 9], reports_existing_arities=[1, 2, 3, 4],
        minimum_conflicting_trimmed_windows=sorted(clauses, key=lambda c: (len(c), c)),
        clause_check_calls=dict(pruned=calls, unpruned=exhaustive_calls),
        abutting_pair=[10, 13], abutting_windows=[first, last], arrow_witnesses=witnesses,
        all_edges_chart_consistent=False, release_trials=len(edges), single_release_survivors=one_release,
        minimum_releases_for_necessary_consistency=1,
        scope="A necessary consistency check. The ten surviving single releases do not certify the actual Eye edit or a legal full key.")
    write("TRIMMED_CHART.json", data)

    provisional = read(OUT / "STAGE2.json")["table"]["window"]
    assert provisional["numeric_hard_bar"] and len(edges) == 149
    table = bundle["header"]["precision"]["window"]
    table.update(treatment="soft", joint_eye_chart_consistent=False,
                 decision="The practice bar passes but the joint Eye trimmed chart is contradictory.")
    chart_pin = pin(OUT / "TRIMMED_CHART.json")
    bundle["header"]["trimmed_chart"] = dict(
        receipt=chart_pin, minimum_window_errors=1,
        single_error_chart_compatible=[r["record"] for r in one_release])
    for r in bundle["constraints"]:
        if r["class"] == "window":
            r["treatment"] = "soft"
        if r["relation"] == "not_all_literal_windows" and tuple(r["window_ids"]) in clauses:
            r["trimmed_variant"] = dict(source_step=1884, receipt_sha256=chart_pin["sha256"],
                                        uses_trimmed_spans=True)
    from es1884_build import partition_report
    hard = {r["class"] for r in bundle["constraints"] if r["treatment"] == "hard"}
    bundle["header"]["hard_letter_partition"] = partition_report(bundle["constraints"], hard)
    write("EYE_SUPPLY.json", bundle, compact=True)
    event("stage3_trimmed_chart_checkpoint", 3, cpu_seconds=round(cpu()-started, 4),
          minimal_clauses=len(clauses), admissible_single_releases=len(one_release),
          minimum_window_errors=1, hard_letter_classes=bundle["header"]["hard_letter_partition"]["classes"])


if __name__ == "__main__":
    audit()
