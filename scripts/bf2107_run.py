"""Run the frozen prefix search on opened practice sheets only."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from math import floor, log2
from statistics import median
from unittest.mock import patch

import sf2097_search as portfolio
from bf2107_audit import audit
from bf2107_pilot import DEPTHS, DEV_CPU, EYE_CPU, PARTICLES, REPEATS, project_case, shape
from bf2107_runtime import (BUILD, GEOMETRY, OUT, ROOT, SIZES, WORK, begin, build,
                            check, checkpoint, cpu, elapsed, initialize, opened, pairs,
                            pinned_json, roundtrip)
from bf2107_search import SPACE, Lexicon, Refuter, Tree, canonical, make_lexicon, search
from cd2089_banks import pattern
from ft1578_runtime import pin, read, verify, write
from pn2020_sheets import source_closure

FREEZE = OUT / "BF2107_V1_SHA256.json"
PLAN = OUT / "BF2107_V1.json"


def stage0():
    begin("STAGE0")
    start = cpu()
    rebuilt = build()
    known = roundtrip()
    checkpoint("KNOWN", status="PASS", **known)
    begin("TOYS")
    toy_start = cpu()
    toy_rows = audit()
    totals = Counter()
    for row in toy_rows:
        totals.update({k: row[k] for k in ("exact_keys_scanned", "comparisons", "feasible", "partial", "infeasible")})
        totals["refuted"] += sum(row["rejected_by_reason"].values())
    checkpoint("TOYS", status="PASS", rows=toy_rows, totals=totals, false_refutations=0,
               cpu_s=round(cpu() - toy_start, 6))
    checkpoint("STAGE0", status="PASS", build=pin(OUT / "STAGE0_BUILD.json"), known=known,
               toys=pin(OUT / "TOYS.json"), cpu_s=round(cpu() - start, 6))


def freeze():
    begin("FREEZE")
    start = cpu()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    if FREEZE.exists():
        raise FileExistsError(FREEZE)
    built = read(OUT / "STAGE0_BUILD.json")
    deps = source_closure(("bf2107_run",))
    native = ROOT / "scripts/bf2107_refute.cpp"
    workbook = pairs()
    lex = make_lexicon()
    write(PLAN, dict(id="bf2107-v1", synthetic_only=True, sizes=list(SIZES), samples=list(DEPTHS),
                     source=[pin(path) for path in [*deps, native]], build=built["prefix_binary"],
                     readers=[*built["binaries"], built["portfolio"], built["range_protocol"], built["range_freeze"]],
                     geometry=pin(GEOMETRY), lexicon=lex, opened=workbook,
                     enumeration="Depth-first by clock cell then lowest-numbered body. Space is fixed; "
                                 "letter classes are named in order of first use. Siblings at a fork must differ. "
                                 "Corpus patterns change the order and all unseen choices remain eligible.",
                     refuter="Rebuild modular equal-glyph relations within each no-move board, then check "
                             "forced reader and glyph collisions and shared-move support bounds. "
                             "Return a rejection only if these necessary conditions conflict for 8–16.",
                     probe="Check every true single-cell prefix. At each recorded clock depth, test every "
                           "wrong lexicon sibling of the true path on the plant and on its column-permutation "
                           "shuffle. Record a common-parent subset to distinguish inherited contradictions.",
                     projection=dict(particles=PARTICLES, repeats=REPEATS, workers=1,
                                     method="Estimate before-truth and full populations by expanding every "
                                            "legal child of sampled parents and resampling proportional to "
                                            "the surviving counts. Retain the exact earlier-sibling strata "
                                            "on the true path. Multiply estimated calls by sampled proposal "
                                            "and prefix-refutation CPU at each cell. The eye cost uses the "
                                            "median of the synthetic full-tree medians at two ideal workers."),
                     pass_rule=dict(true_survives=8, dev_count_in_budget=4, dev_cpu_s=DEV_CPU,
                                    eye_cpu_s=EYE_CPU),
                     development=dict(sheets=[f"2097-D{i}" for i in range(1, 5)],
                                      candidates_per_sheet=1, combined_cpu_s=DEV_CPU, read_bar=2)))
    write(FREEZE, dict(id="bf2107-v1", protocol=pin(PLAN), status="FROZEN_BEFORE_STAGE1"))
    checkpoint("FREEZE", status="FROZEN", protocol=pin(FREEZE), cpu_s=round(cpu() - start, 6))


def verified():
    plan = pinned_json(read(FREEZE)["protocol"])
    for spec in [*plan["source"], *plan["readers"], plan["build"], plan["geometry"], plan["lexicon"]["file"]]:
        verify(spec)
    return plan


def stage1():
    begin("STAGE1")
    start = cpu()
    plan = verified()
    geometry = pinned_json(plan["geometry"])
    tree = Tree.published(geometry)
    lexicon = Lexicon()
    lex_books = {b["book"] for b in plan["lexicon"]["books"]}
    structural, suffix = shape(tree)
    results = {}
    matched = defaultdict(Counter)
    for i, (name, pins) in enumerate(sorted(plan["opened"].items())):
        check()
        glyphs, plaintext, book = opened(name, pins)
        assert book not in lex_books, (name, book)
        row = project_case(i, name, tree, geometry, lexicon, suffix, glyphs, plaintext)
        row["book"] = book
        row["dev_gap_bits"] = log2(row["before_truth"]["cpu_s"] / DEV_CPU)
        results[name] = row
        for depth, counts in row["matched"].items():
            matched[depth].update(counts)
        write(WORK / "stage1-progress.json", results)
        print(name, row["safety"], f"dev gap {row['dev_gap_bits']:.2f} bits", flush=True)

    eye_cpu = median(row["full"]["cpu_s"] for row in results.values())
    in_budget = sum(row["before_truth"]["cpu_s"] <= DEV_CPU for row in results.values())
    safe = sum(row["safety"] == len(tree.parents) for row in results.values())
    ok = safe == 8 and in_budget >= 4 and eye_cpu <= EYE_CPU
    full = [row["full"]["cpu_s"] / 7200 for row in results.values()]
    checkpoint("STAGE1", status="PASS" if ok else "FAIL", protocol=pin(FREEZE), safe=safe,
               true_prefixes=sum(row["safety"] for row in results.values()), in_budget=in_budget,
               sheets=results, matched=matched, geometry=structural,
               eye=dict(cpu_s=eye_cpu, two_worker_h=eye_cpu / 7200, range_two_worker_h=[min(full), max(full)],
                        gap_bits=log2(eye_cpu / EYE_CPU)),
               cpu_s=round(cpu() - start, 6))


def development_candidate(directory, glyphs, planted, remaining):
    case = dict(n=83, width=0, reader_count=27, ciphertext=glyphs, pattern=pattern(planted))
    directory.mkdir(parents=True, exist_ok=True)
    packet = directory / "input.json"
    write(packet, case)
    spec = pin(packet)
    screen = {}
    for width in range(SIZES[0], SIZES[1] + 1):
        available = floor(remaining - sum(row["cpu_s"] for row in screen.values()) - 1)
        if available <= 0:
            return dict(status="CAPPED", key=None, screen=screen)
        row = portfolio.solve(directory / "screen" / str(width), spec, width, min(30, available))
        screen[width] = row
        if row["status"] in {"KEY", "AWAKE_LIMIT"}:
            break
    if any(row["status"] == "AWAKE_LIMIT" for row in screen.values()):
        return dict(status="AWAKE_LIMIT", key=None, screen=screen)
    with patch.object(portfolio, "PORTFOLIO_CAP", remaining):
        return portfolio.portfolio(directory, spec, screen, False)


class SearchCap(Exception):
    pass


def stage2():
    start = cpu()
    pilot = read(OUT / "STAGE1.json")
    if pilot["status"] != "PASS":
        checkpoint("STAGE2", status="NOT_RUN", reason="Stage 1 did not meet all three entry thresholds",
                   reads=None, fresh_packets=0, cpu_s=0)
        return
    begin("STAGE2")
    plan = verified()
    geometry = pinned_json(plan["geometry"])
    tree = Tree.published(geometry)
    lexicon = Lexicon()
    rows = {}
    with patch.multiple(portfolio, BUILD=BUILD, time_left=lambda: 14400 - elapsed()):
        for name in plan["development"]["sheets"]:
            check()
            glyphs, text, _ = opened(name, plan["opened"][name])
            case_start = cpu()
            row = dict(top_is_truth=False, read=False, correct=None)

            def heartbeat():
                check()
                if cpu() - case_start >= DEV_CPU - 1:
                    raise SearchCap

            try:
                top = next(search(tree, lexicon, Refuter(tree, glyphs), heartbeat), None)
            except SearchCap:
                top = None
            row["search_cpu_s"] = cpu() - case_start
            if top is not None:
                row["top_is_truth"] = top == canonical(tree.gather(text), SPACE)
                remaining = floor(DEV_CPU - row["search_cpu_s"] - 1)
                found = development_candidate(WORK / "development" / name, glyphs, tree.bodies(top), remaining)
                _, answer = plan["opened"][name]
                truth = pinned_json(answer["file"])
                # Fit a single shared naming if the first survivor is a different opening.
                ignored = [[(b, t) for b in range(9) for t in range(30)]] if not row["top_is_truth"] else []
                portfolio.score(found, truth, ignored)
                row.update(read=found["read"], correct=found["correct"], reader=found)
            row["cpu_s"] = round(cpu() - case_start, 6)
            rows[name] = row
            write(WORK / "stage2-progress.json", rows)
    reads = sum(row["read"] for row in rows.values())
    checkpoint("STAGE2", status="PASS" if reads >= 2 else "FAIL", sheets=rows, reads=reads,
               top_truth=sum(row["top_is_truth"] for row in rows.values()), fresh_packets=0,
               cpu_s=round(cpu() - start, 6))


def main():
    options = ArgumentParser(description=__doc__)
    options.add_argument("stage", choices=("stage0", "freeze", "stage1", "stage2"))
    name = options.parse_args().stage
    initialize()
    try:
        globals()[name]()
    except (Exception, KeyboardInterrupt) as error:
        checkpoint(f"{name.upper()}_ERROR", status="ERROR", reason=f"{type(error).__name__}: {error}")
        raise


if __name__ == "__main__":
    main()
