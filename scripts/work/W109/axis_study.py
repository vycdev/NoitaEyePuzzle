"""Measure noncyclic certificates at three different chart information levels."""

from collections import Counter
from hashlib import sha256
from itertools import permutations, product
from time import perf_counter, process_time

from axis_solver import AXES, affine_with_unknown_letters, solve_one_axis
from common import ORDER, RESULTS, TOTAL, digest, read_json, write_json
from dose import ARMS, form_tables, load_templates
from prepare import BOOKS, draw_source, glyph_trace, inverse, multiplier_pool, read_runes, rng_for
from rank_fixture import pool_after_join


DOSES = (8, 16, 24, 36, 72, 144)
CPU_LIMIT = 240


def tiny_audit():
    p = 5
    axes = list(permutations(range(p)))
    rng = rng_for("axis", "tiny", 1, "oracle")
    stats = Counter()
    for test in range(256):
        chart = [rng.choice(axes) for _ in AXES]
        output = inverse(chart[2])
        known = test % 3
        omitted = rng.randrange(p)
        cells = [
            (x, b, output[(chart[0][x] + chart[1][b]) % p])
            for x, b in product(range(p), repeat=2)
        ]
        pool = [cell for cell in cells if cell[known] != omitted]
        prefix = rng.sample(pool, rng.randint(8, 16))
        known_coords = list(chart[known])
        arm = "true"
        if test >= 128:
            changed = rng.choice(sorted({cell[known] for cell in prefix}))
            known_coords[omitted], known_coords[changed] = known_coords[changed], known_coords[omitted]
            assert sum(known_coords[v] != chart[known][v] for v in {cell[known] for cell in prefix}) == 1
            arm = "one_change"
        coordinate_choices = [axes if i != known else [known_coords] for i in range(3)]
        brute = any(
            all((row[x] + letter[b]) % p == output_coords[y] for x, b, y in prefix)
            for row, letter, output_coords in product(*coordinate_choices)
        )
        result = solve_one_axis(prefix, AXES[known], known_coords, p, float("inf"))
        assert result["status"] == ("SAT" if brute else "UNSAT")
        stats[f"{arm}_cases"] += 1
        stats[f"{arm}_sat"] += brute
    return stats


def source_pool():
    history, pool = pool_after_join()
    rank = read_json(RESULTS / "rank_replay.json")["cases"].values()
    used = set()
    for case in rank:
        if case["arm"] == "ordinary":
            own, _ = history[case["language"]]
            start = case["offset"]
            own.setdefault(case["rune"], []).append((start, start + TOTAL))
            used.add(tuple(case["slope"]))
    pool = [pair for pair in pool if pair not in used]
    state = [
        item for language in BOOKS for item in read_json(RESULTS / f"dose_cases_{language}.json")
    ]
    used_templates = {case["template"] for case in state}
    template_pool = [i for i in range(len(load_templates())) if i not in used_templates]
    for language in BOOKS:
        for i in range(1, 17):
            template_pool.pop(rng_for("precision", language, i, "template").randrange(len(template_pool)))
    templates = [(i, base) for i, base in enumerate(load_templates()) if i in template_pool]
    return history, pool, templates


def axis_study_case(language, case, runes, used, pairs, templates, squares, deadline):
    cohort = "axis"
    rune, offset, source = draw_source(
        runes, used, TOTAL, rng_for(cohort, language, case, "source")
    )
    q, n = pairs.pop(rng_for(cohort, language, case, "multiplier").randrange(len(pairs)))
    template, (a, theta) = templates.pop(rng_for(cohort, language, case, "template").randrange(len(templates)))
    rng = rng_for(cohort, language, case, "chart")
    alphabet = sorted(set(source))
    assignment = dict(zip(alphabet, rng.sample(range(ORDER), len(alphabet))))
    shift = rng.randrange(ORDER)
    glyphs = rng.sample(range(ORDER), ORDER)
    chart = inverse(glyphs)
    reset = glyphs[rng.randrange(ORDER)]
    axes = {"row": chart, "letter": list(range(ORDER)), "symbol": glyphs}
    cyclic = rng_for(cohort, language, case, "cyclic-chart")
    r, b, t = [cyclic.sample(range(ORDER), ORDER) for _ in AXES]
    tables = form_tables(a, theta, q, n, shift, axes, squares, replay=False)
    tables["cyclic"] = [[t[(x + k) % ORDER] for k in b] for x in r]
    sequence = [assignment[char] for char in source]
    reports = {}
    for arm in ARMS:
        trail = glyph_trace(tables[arm], reset, sequence)
        trace = list(zip(trail, sequence, trail[1:]))
        if arm == "cyclic":
            supplied = dict(zip(AXES, (r, b, inverse(t))))
            assert all(y == t[(r[x] + b[k]) % ORDER] for x, k, y in trace)
        else:
            supplied = dict(zip(AXES, (chart, list(range(ORDER)), chart)))
            for x, k, y in trace:
                d = (k - chart[x]) % ORDER
                slope = q if pow(d, (ORDER - 1) // 2, ORDER) == 1 else n
                delta = {"quadratic": slope * d, "sparse": theta[d], "affine": a * d}[arm]
                assert chart[y] == (chart[x] + delta + shift) % ORDER
        prefix_reports = {}
        for dose in DOSES:
            prefix = trace[:dose]
            distinct = sorted(set(prefix))
            checks = {}
            for axis in AXES:
                original = solve_one_axis(distinct, axis, supplied[axis], ORDER, deadline)
                if dose == DOSES[-1]:
                    transformed = [(3 * value + 17) % ORDER for value in supplied[axis]]
                    shifted = solve_one_axis(distinct, axis, transformed, ORDER, deadline)
                    assert "UNKNOWN" in (original["status"], shifted["status"]) or original["status"] == shifted["status"]
                    original["gauged_status"] = shifted["status"]
                checks[axis] = original
            if arm != "cyclic":
                charted = [(chart[x], k, chart[y]) for x, k, y in prefix]
                checks["charted_no_ranks"] = affine_with_unknown_letters(charted, ORDER)
            prefix_reports[dose] = checks
        reports[arm] = {"trace_sha256": digest(trail), "doses": prefix_reports}
    return {
        "language": language, "case": case, "rune": rune, "offset": offset,
        "slopes": (q, n), "template": template, "source_sha256": sha256(source.encode()).hexdigest(),
        "arms": reports,
    }


def summarize(cases):
    stats = {}
    for item in cases:
        for arm, disclosure in item["arms"].items():
            for dose, checks in disclosure["doses"].items():
                row = stats.setdefault(arm, {}).setdefault(dose, {})
                for axis, result in checks.items():
                    count = row.setdefault(axis, Counter())
                    count[result["status"]] += 1
                    count["gauge_checked"] += "gauged_status" in result and "UNKNOWN" not in (
                        result["status"], result["gauged_status"]
                    )
                    if "certificate" in result:
                        count[result["certificate"]["kind"]] += 1
                    if "witness" in result:
                        count["witness_cells"] += len(result["witness"])
    return stats


def main():
    before, cpu = perf_counter(), process_time()
    tiny = tiny_audit()
    history, pool, templates = source_pool()
    squares, _, _ = multiplier_pool()
    all_cases = []
    for language in BOOKS:
        runes, _ = read_runes(language)
        used, _ = history[language]
        cases = []
        for i in range(1, 9):
            if process_time() >= cpu + CPU_LIMIT:
                break
            cases.append(axis_study_case(
                language, i, runes, used, pool, templates, squares, cpu + CPU_LIMIT,
            ))
        for intervals in used.values():
            sorted_intervals = sorted(intervals)
            assert all(a[1] <= b[0] for a, b in zip(sorted_intervals, sorted_intervals[1:]))
        all_cases.extend(cases)
        # Separate receipts preserve every replayable witness at this size.
        for arm in ARMS:
            records = [
                {**{k: v for k, v in case.items() if k != "arms"}, **case["arms"][arm]}
                for case in cases
            ]
            write_json(RESULTS / f"axis_{language}_{arm}.json", records)

    summary = summarize(all_cases)
    controls_clean = all(
        not row["UNSAT"]
        for arm in ("cyclic", "affine") for dose in summary[arm].values() for row in dose.values()
    )
    complete = len(all_cases) == 16
    result = {
        "cases": len(all_cases), "disclosures": len(all_cases) * len(ARMS) * len(DOSES),
        "tiny": tiny, "controls_clean": controls_clean, "complete": complete,
        "summary": summary, "seconds": perf_counter() - before, "cpu_seconds": process_time() - cpu,
    }
    write_json(RESULTS / "axis_summary.json", result)
    print(f"{result['disclosures']} disclosures in {result['seconds']:.3f}s, tiny {dict(tiny)}")
    for arm in ARMS:
        print(arm, [[dose, *(summary[arm][dose][axis]["UNSAT"] for axis in summary[arm][dose])]
                    for dose in DOSES])


if __name__ == "__main__":
    main()
