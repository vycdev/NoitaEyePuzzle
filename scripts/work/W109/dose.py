"""Fresh natural-text traces for chart-free and charted noncyclic certificates."""

from collections import Counter
from hashlib import sha256
from itertools import permutations, product
import sys
from time import perf_counter, process_time

from common import ORDER, RESULTS, ROOT, TOTAL, digest, read_json, write_json
from prepare import BOOKS, draw_source, glyph_trace, inverse, read_runes, rng_for

sys.path.insert(0, str(ROOT / "scripts/work/W076"))
from allocation import direct_replay
from linear import direct_equalities, first_certificate, graph_equalities, row_equations
from orientation import paths_from_base, paths_from_output, summarize_third
from qualify import chart_table, check_latin, multiplier_pool
from six_cell import packet_report
from sparse_dose import form_tables, load_templates


DOSES = (48, 96, 144, 192, 288, 384, 576, 768)
ARMS = ("quadratic", "sparse", "affine", "cyclic")
CASES_PER_LANGUAGE = 16
CPU_LIMIT = 1200


def affine_fit(points, p):
    entries = sorted(points.items())
    if not entries:
        return (2, 0), None
    d0, y0 = entries[0]
    if len(entries) == 1:
        return (2, (y0 - 2 * d0) % p), None
    d1, y1 = entries[1]
    slope = (y1 - y0) * pow(d1 - d0, -1, p) % p
    if slope in (0, 1):
        return None, entries[:2]
    shift = (y0 - slope * d0) % p
    for d, y in entries[2:]:
        if (d1 - d0) * (y - y0) % p != (d - d0) * (y1 - y0) % p:
            return None, [(d0, y0), (d1, y1), (d, y)]
    return (slope, shift), None


def affine_menu(p):
    for d, y in product(range(p), repeat=2):
        yield (d, y), [(a, c) for a, c in product(range(2, p), range(p)) if (a * d + c) % p == y]


def additive_isotope(theta, p):
    table = [[(x + theta[(b - x) % p]) % p for b in range(p)] for x in range(p)]
    row_for_label = inverse([row[0] for row in table])
    col_for_label = inverse(table[0])
    loop = [[table[r][c] for c in col_for_label] for r in row_for_label]
    return all(loop[loop[x][y]][z] == loop[x][loop[y][z]] for x, y, z in product(range(p), repeat=3))


def tiny_audit():
    audited = {}
    for p in (3, 5, 7):
        counts = Counter()
        affine_laws = [(a, c) for a, c in product(range(2, p), range(p))]
        for theta in permutations(range(p)):
            if len({(value - d) % p for d, value in enumerate(theta)}) != p:
                continue
            counts["full"] += 1
            law, _ = affine_fit(dict(enumerate(theta)), p)
            assert additive_isotope(theta, p) == (law is not None)
            counts["affine"] += law is not None
            for mask in range(1 << p):
                partial = {d: theta[d] for d in range(p) if mask & (1 << d)}
                law, witness = affine_fit(partial, p)
                brute = [(a, c) for a, c in affine_laws if all((a * d + c) % p == y for d, y in partial.items())]
                assert (law is not None) == bool(brute)
                assert law is None or law in brute
                assert witness is None or not any(
                    all((a * d + c) % p == y for d, y in witness) for a, c in affine_laws
                )
                counts["partial"] += 1
        audited[p] = counts
    return audited


def verify_weighted_cells(cells, certificate):
    letters = certificate["letters"]
    support = {(x, letters[b], y) for x, b, y in cells}
    total = Counter()
    for x, b, y, weight in certificate["weighted_cells"]:
        assert (x, b, y) in support
        total[x] += weight
        total[ORDER + y] -= weight
        total[2 * ORDER + letters.index(b)] += weight
    left, right = certificate["forced_indices"]
    axes = lambda i: min(i // ORDER, 2)
    assert left != right and axes(left) == axes(right)
    assert {i: w % ORDER for i, w in total.items() if w % ORDER} == {left: 1, right: ORDER - 1}


def scan_prefix(rows, chart, altered, doses, affine_laws):
    reports = {}
    weighted = None
    for dose in doses:
        prefix = rows[:dose]
        columns = {}
        for x, b, y in prefix:
            assert columns.setdefault(b, {}).setdefault(x, y) == y
        assert all(len(move) == len(set(move.values())) for move in columns.values())
        local = packet_report(columns)
        assert direct_replay(columns) == local
        third = summarize_third(paths_from_output(columns))
        assert third == summarize_third(paths_from_base(columns))
        letters = sorted(columns)
        cells = [(x, i, y) for i, b in enumerate(letters) for x, y in sorted(columns[b].items())]
        equations = row_equations(cells, ORDER)
        forced = graph_equalities(cells, ORDER, len(letters))
        assert forced == direct_equalities(equations, ORDER, len(letters))
        assert forced or not (any(local["failures"]) or third["failures"])
        if forced and weighted is None:
            weighted = {"dose": dose, **first_certificate(cells, equations, forced[0], ORDER, letters)}
            verify_weighted_cells(cells, weighted)
        entry = {
            "cells": len(cells), "letters": len(letters),
            "defined": [*local["defined"], third["defined"]],
            "failures": [*local["failures"], third["failures"]],
            "local_digests": [local["digest"], third["digest"]],
            "forced_pairs": len(forced), "forced_sha256": digest(forced),
        }
        if chart is not None:
            charted = [(chart[x], b, chart[y]) for x, b, y in prefix]
            points = {(b - x) % ORDER: (y - x) % ORDER for x, b, y in charted}
            assert len(points) == len(set(points.values())) == len({(y - d) % ORDER for d, y in points.items()})
            assert all(points[(b - x) % ORDER] == (y - x) % ORDER for x, b, y in charted)
            fit, witness = affine_fit(points, ORDER)
            compatible = [
                (a, c) for a, c in affine_laws[next(iter(points.items()))]
                if all((a * d + c) % ORDER == y for d, y in points.items())
            ]
            assert (fit is not None) == bool(compatible)
            if fit is not None:
                a, c = fit
                assert fit in compatible and all(y == ((1 - a) * x + a * b + c) % ORDER for x, b, y in charted)
            else:
                assert not any(
                    all((a * d + c) % ORDER == y for d, y in witness)
                    for a, c in affine_laws[witness[0]]
                )
            entry.update({
                "differences": len(points), "affine_fit": fit, "affine_obstruction": witness,
                "changed_differences_seen": len(points.keys() & altered),
            })
        reports[dose] = entry
    return {"reports": reports, "weighted_first": weighted}


def run_case(language, case, runes, occupied, pool, templates, squares, laws, deadline):
    cohort = "dose"
    rune, offset, source = draw_source(
        runes, occupied, DOSES[-1], rng_for(cohort, language, case, "source")
    )
    q, n = pool.pop(rng_for(cohort, language, case, "multiplier").randrange(len(pool)))
    template_index, (a, base) = templates.pop(rng_for(cohort, language, case, "template").randrange(len(templates)))
    changed = {d for d, y in enumerate(base) if y != a * d % ORDER}
    assert len(changed) == 6
    rng = rng_for(cohort, language, case, "chart")
    alphabet = sorted(set(source))
    assignment = dict(zip(alphabet, rng.sample(range(ORDER), len(alphabet))))
    shift = rng.randrange(ORDER)
    glyphs = rng.sample(range(ORDER), ORDER)
    reset = glyphs[rng.randrange(ORDER)]
    axes = {"row": inverse(glyphs), "letter": list(range(ORDER)), "symbol": glyphs}
    cyclic_rng = rng_for(cohort, language, case, "cyclic-chart")
    cyclic_axes = [cyclic_rng.sample(range(ORDER), ORDER) for _ in range(3)]
    tables = form_tables(a, base, q, n, shift, axes, squares, replay=False)
    tables["cyclic"] = chart_table(*cyclic_axes, lambda x, b: (x + b) % ORDER)
    check_latin(tables["cyclic"])
    letters = [assignment[char] for char in source]
    changed_indices = {}
    audit = {}
    reports = {}
    for arm in ARMS:
        if process_time() >= deadline:
            return None
        trail = glyph_trace(tables[arm], reset, letters)
        rows = list(zip(trail, letters, trail[1:]))
        chart = axes["row"] if arm != "cyclic" else None
        if arm == "cyclic":
            r, c, symbols = cyclic_axes
            assert all(y == symbols[(r[x] + c[b]) % ORDER] for x, b, y in rows)
        else:
            for i, (x, b, y) in enumerate(rows):
                d = (b - chart[x]) % ORDER
                slope = q if pow(d, (ORDER - 1) // 2, ORDER) == 1 else n
                increment = {"affine": a * d, "quadratic": slope * d, "sparse": base[d]}[arm]
                assert chart[y] == (b - d + increment + shift) % ORDER
                if arm == "sparse" and d in changed:
                    changed_indices.setdefault(d, i)
        reports[arm] = scan_prefix(rows, chart, changed if arm == "sparse" else set(), DOSES, laws)
        audit[arm] = digest(trail)

    return {
        "language": language, "case": case, "rune": rune, "offset": offset,
        "source_sha256": sha256(source.encode()).hexdigest(), "slopes": (q, n),
        "template": template_index, "sparse_affine_slope": a, "shift": shift,
        "changed_indices": changed_indices, "trace_sha256": audit, "arms": reports,
    }


def summarize(cases):
    totals = {arm: {dose: Counter() for dose in DOSES} for arm in ARMS}
    first = {arm: {method: Counter() for method in ("seven", "six", "linear", "charted")} for arm in ARMS}
    for case in cases:
        for arm, disclosure in case["arms"].items():
            earliest = {}
            for dose, entry in disclosure["reports"].items():
                row = totals[arm][dose]
                row["cases"] += 1
                hits = {
                    "seven": bool(entry["failures"][0]), "six": any(entry["failures"][1:]),
                    "linear": bool(entry["forced_pairs"]),
                    "charted": arm != "cyclic" and entry["affine_fit"] is None,
                }
                for method, hit in hits.items():
                    row[method] += hit
                    if hit:
                        earliest.setdefault(method, dose)
                row["seven_no_defined"] += entry["defined"][0] == 0
                row["six_no_defined"] += not any(entry["defined"][1:])
                row["linear_only"] += hits["linear"] and not hits["six"]
                row["cells"] += entry["cells"]
                row["letters"] += entry["letters"]
                row["differences"] += entry.get("differences", 0)
                row["changed_seen"] += entry.get("changed_differences_seen", 0) > 0
            for method in first[arm]:
                first[arm][method][str(earliest.get(method, "none"))] += 1
    return totals, first


def main():
    start, cpu = perf_counter(), process_time()
    tiny = tiny_audit()
    laws = dict(affine_menu(ORDER))
    squares, _, eligible = multiplier_pool()
    historical = read_json(RESULTS / "main_replay.json")["cases"].values()
    main_cases = [case for case in historical if case["arm"] == "parker"]
    used_slopes = {tuple(case["plant"]["slopes"]) for case in main_cases}
    pool = [pair for pair in eligible if pair not in used_slopes]
    templates = list(enumerate(load_templates()))
    all_cases = []
    for language in BOOKS:
        runes, _ = read_runes(language)
        occupied = {}
        for case in main_cases:
            if case["language"] == language:
                first = case["source_letter_offset"]
                occupied.setdefault(case["source_rune"], []).append((first, first + TOTAL))
        cases = []
        for case in range(1, CASES_PER_LANGUAGE + 1):
            entry = run_case(language, case, runes, occupied, pool, templates, squares, laws, cpu + CPU_LIMIT)
            if entry is None:
                break
            cases.append(entry)
        for rune, intervals in occupied.items():
            ordered = sorted(intervals)
            assert all(left[1] <= right[0] for left, right in zip(ordered, ordered[1:]))
        write_json(RESULTS / f"dose_cases_{language}.json", cases)
        all_cases.extend(cases)
        print(f"completed {language} {len(cases)} cases at {perf_counter() - start:.2f} s", flush=True)

    totals, first = summarize(all_cases)
    controls_clean = all(
        not any(row[name] for name in ("seven", "six", "linear", "charted"))
        for arm in ("cyclic", "affine") for row in totals[arm].values()
    )
    complete = len(all_cases) == 2 * CASES_PER_LANGUAGE
    receipt = {
        "status": "COMPLETE" if complete and controls_clean else "UNCLEAR",
        "cases": len(all_cases), "disclosures": len(all_cases) * len(ARMS) * len(DOSES),
        "tiny": tiny, "controls_clean": controls_clean, "totals": totals, "first_doses": first,
        "seconds": perf_counter() - start, "cpu_seconds": process_time() - cpu,
    }
    write_json(RESULTS / "dose_summary.json", receipt)
    print(f"{receipt['status']} {receipt['disclosures']} disclosures in {receipt['seconds']:.3f}s")
    for arm in ARMS:
        print(arm, [[dose, *(totals[arm][dose][name] for name in ("seven", "six", "linear", "charted"))] for dose in DOSES])


if __name__ == "__main__":
    main()
