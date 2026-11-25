"""Calibrate on opened and development decks, then run the frozen coverage test."""

from collections import Counter
from random import Random
import sys
from time import process_time

from ft1578_runtime import ROOT, awake, free_disk, pin, read, verify, write
import ho1783_run as h
from jr1787_stage0 import TAGS, prefix
from nj1775_model import bank as draw_bank
import sp1788_paths as paths
import sp1788_rank as ranker
import sp1788_replay as run

OUT = run.OUT
WORK = run.WORK
NULL_DRAWS = 999
NULL_P = .025


def source():
    rule = read(ROOT / "results/handoff_1783_20261125/FREEZE.json")
    return h.practice(rule["books"])


def soundness(seeds, practice, books):
    started = process_time()
    rows = {}
    for tag in seeds["groups"]["soundness"]:
        h.require_time()
        packet, key, draw = run.draw(tag, practice, books, seeds)
        short = prefix(packet, h.CUTS)
        evidence = paths.audit(packet, key, paths.pairs(short))
        rows[tag] = dict(evidence=evidence, draw=draw)
    total = Counter()
    for row in rows.values():
        total.update(row["evidence"])
    return h.checkpoint("SOUNDNESS", status="PASS", decks=len(rows), mismatches=0,
                        totals=dict(total), rows=rows, cpu_seconds=process_time() - started)


def score(tag, packet, *, null=False):
    supplied = prefix(packet, h.CUTS)
    source_path = WORK / "inputs" / f"{tag}.path-input.json"
    output = WORK / "workers" / f"{tag}.paths.json"
    fitted, layout_timing = h.layout_case(tag, supplied)
    if null:
        assert fitted and fitted["status"] == "PROVED_KEYLESS", (tag, fitted)
    else:
        assert fitted and fitted["status"] == "READY", (tag, fitted)
    write(source_path, dict(supplied=supplied, fitted=fitted))
    output.unlink(missing_ok=True)
    path_timing = h.simple_worker(tag + "-paths", "paths", 60, source_path, output)
    assert path_timing["status"] == "FINISHED", (tag, path_timing)
    result = read(output)
    count = {str(x) for body in packet["crib"] for x in body}
    anchor = result["anchor"]
    truth = {letter: (packet["sites"][int(letter)] - packet["sites"][anchor]) % paths.N
             for letter in sorted(count, key=int)}
    meta = dict(layout=layout_timing, paths=path_timing, fitted_status=fitted["status"],
                root_witness=fitted.get("witness"), scorer_input=pin(source_path), scorer_output=pin(output),
                anchor=anchor, path_pairs=result["path_pairs"])
    print(tag, "layout CPU", layout_timing["cpu_seconds"], "path CPU", path_timing["cpu_seconds"], flush=True)
    return result["rows"], truth, meta


def fits(rows, recipe):
    ranks = ranker.ranked_sites(rows, recipe["weight"])
    menu = ranker.allocate(ranks, recipe["shape"], recipe.get("temperature"))
    return ranks, menu


def plant(tag, packet, seed_info=None):
    rows, truth, meta = score(tag, packet)
    meta["draw"] = seed_info
    return rows, truth, meta


def site_rank(ranking, site):
    return next((i for i, (_, _, candidate) in enumerate(ranking, 1) if candidate == site), None)


def recheck_archive(tag, rows, truth):
    saved = read(run.JOINT / "STAGE0.json")["case_ranks"][tag]["840"]
    assert set(saved["rows"]) == set(rows) == set(truth), tag
    for letter, row in rows.items():
        old = saved["rows"][letter]
        assert old["true_site"] == truth[letter]
        assert old["fitted_site"] == row["fitted_site"] and old["occurrences"] == row["occurrences"]
        assert [x[:3] for x in row["candidates"]] == old["candidates"], (tag, letter)
    return len(rows)


def case_grade(case, rule):
    rows, truth, meta = case
    baseline = {"weight": 0, "shape": "8x4"}
    base_ranks, base_menu = fits(rows, baseline)
    combined_ranks, menu = fits(rows, rule)
    _, matched_menu = fits(rows, rule | {"weight": 0})
    by_letter = {}
    for letter, actual in truth.items():
        row = rows.get(letter, {})
        left, right = base_ranks.get(letter, []), combined_ranks.get(letter, [])
        by_letter[letter] = dict(
            count=row.get("occurrences", 0), true_site=actual, fitted_site=row.get("fitted_site"),
            frozen_rank=site_rank(left, actual), combined_rank=site_rank(right, actual),
            frozen_menu=base_menu.get(letter, []), combined_menu=menu.get(letter, []),
            frozen_top4=[entry[2] for entry in left[:4]], combined_top4=[entry[2] for entry in right[:4]],
            learned=row.get("learned"), cross_letter_gaps=row.get("same_glyph_cross_letter_gaps", []),
            same_letter_gaps=row.get("same_glyph_same_letter_gaps", []))
    return dict(meta=meta, rows=by_letter, frozen=ranker.grade_menu(base_menu, truth),
                combined=ranker.grade_menu(menu, truth), frozen_matched_shape=ranker.grade_menu(matched_menu, truth))


def development(seeds, practice, books):
    rows = {}
    checks = 0
    for tag in TAGS:
        packet = read(WORK / "inputs" / f"{tag}.packet.json")
        rows[tag] = plant(tag, packet)
        checks += recheck_archive(tag, *rows[tag][:2])
    for tag in seeds["groups"]["dev"]:
        packet, key, draw = run.draw(tag, practice, books, seeds)
        rows[tag] = plant(tag, packet, draw | run.save_case(tag, packet, key))

    attempts, fitted = [], []
    for recipe in ranker.recipe_specs():
        results = {tag: case_grade(case, recipe) for tag, case in rows.items()}
        covered = sum(item["combined"]["covered"] for item in results.values())
        missing = sum(len(item["combined"]["missing"]) for item in results.values())
        top_four = sum(grade["combined_rank"] is not None and grade["combined_rank"] <= 4
                       for item in results.values() for grade in item["rows"].values())
        banks = sum(item["combined"]["banks"] for item in results.values())
        choice = (covered, -missing, top_four, -banks)
        attempts.append(dict(recipe=recipe, covered=covered, missing=missing, top_four=top_four, banks_sum=banks))
        fitted.append((choice, recipe, results))
    _, picked, results = max(fitted, key=lambda item: item[0])
    print("development fit", picked, "coverage",
          sum(item["combined"]["covered"] for item in results.values()), flush=True)
    h.checkpoint("DEVELOPMENT", status="COMPLETE", archive_rows_reproduced=checks,
                 cases=results, recipe_scan=attempts, selected=picked)
    h.checkpoint("POWER_FREEZE", status="FIXED_BEFORE_HOLDOUT", selected=picked,
                 source_pins=[pin(ROOT / "scripts" / f"sp1788_{name}.py")
                              for name in ("worker", "replay", "paths", "rank", "stage1")],
                 development=pin(OUT / "DEVELOPMENT.json"), seeds=pin(OUT / "SEEDS.json"),
                 budget=ranker.BUDGET, gate=dict(covered=5, holdouts=6,
                     beat="Must exceed the frozen 8x4 menu coverage. Also report frozen on the selected menu shape."),
                 baseline=dict(weight=0, shape="8x4"),
                 candidate_menu="Keep all used peer sites fitted and fixed during each local ranking. Do not use unused fillers.",
                 calibration_order="Maximize deck coverage, minimize missing letters, maximize correct top-four ranks, minimize sum of bank products. Break remaining ties by scan order.",
                 control=dict(sham_draws=NULL_DRAWS, tail_cutoff=NULL_P,
                              statistic="Non-anchor used-site top-four count. Plus-one upper-tail against unrelated non-adjacent banks.",
                              leakage_stop="Any full-menu coverage or top-four enrichment with plus-one p <= .025 for either control.",
                              reset_fallback="If the frozen common-reset check contradicts the shuffle, use a within-message seed bank for the same path scorer. All results stay diagnostic."),
                 path_horizon=paths.HORIZON, vote_horizon=paths.LEARN_HORIZON)


def shuffle(packet, shuffle_seed):
    rng = Random(shuffle_seed)
    text = []
    for row, cut in zip(packet["crib"], h.CUTS, strict=True):
        first, last = row[:cut], row[cut:]
        rng.shuffle(first)
        rng.shuffle(last)
        assert first != row[:cut] and Counter(first) == Counter(row[:cut])
        text.append(first + last)
    return packet | {"crib": text}


def null_grade(tag, packet, rule):
    rows, truth, meta = score(tag, packet, null=True)
    result = case_grade((rows, truth, meta), rule)
    ranks, _ = fits(rows, rule)
    anchor = str(meta["anchor"])
    top = {x: {r[2] for r in ranking[:4]} for x, ranking in ranks.items() if x != anchor}

    def statistic(sites):
        origin = sites[int(anchor)]
        return sum((sites[int(x)] - origin) % paths.N in candidates for x, candidates in top.items())

    observed = statistic(packet["sites"])
    reference = Counter(statistic(draw_bank("no-adjacent", run.seed(f"{tag}/sham-bank/{i}")))
                        for i in range(NULL_DRAWS))
    p = (1 + sum(n for score, n in reference.items() if score >= observed)) / (NULL_DRAWS + 1)
    return result | dict(non_anchor_top4=observed, eligible_sites=len(top), sham_counts=dict(reference),
                         upper_p=p, leakage=p <= NULL_P or result["combined"]["covered"])


def holdout(seeds, practice, books):
    rule = read(OUT / "POWER_FREEZE.json")
    assert rule["status"] == "FIXED_BEFORE_HOLDOUT"
    for spec in rule["source_pins"]:
        verify(spec)
    freeze_path = OUT / "POWER_FREEZE.json"
    file_key = str(freeze_path.relative_to(ROOT))
    assert h.git("show", f"origin/main:{file_key}") == freeze_path.read_bytes()
    selected = rule["selected"]
    nulls, cases = {}, {}
    datasets = {}
    for tag, spec in seeds["shuffles"].items():
        parent = spec["parent"]
        packet, key, draw = run.draw(parent, practice, books, seeds)
        datasets[parent] = (packet, key, draw)
        shuffled = shuffle(packet, spec["seed"])
        path = WORK / "inputs" / f"{tag}.packet.json"
        write(path, shuffled)
        nulls[tag] = null_grade(tag, shuffled, selected) | {"packet": pin(path), "parent_draw": draw}
    leakage = any(row["leakage"] for row in nulls.values())
    h.checkpoint("SHUFFLES", status="LEAKAGE_STOP" if leakage else "PASS", cases=nulls)
    if leakage:
        return h.checkpoint("STAGE1", status="LEAKAGE_STOP", selected=selected)
    for tag in seeds["groups"]["holdout"]:
        packet, key, draw = datasets[tag] if tag in datasets else run.draw(tag, practice, books, seeds)
        cases[tag] = case_grade(plant(tag, packet, draw | run.save_case(tag, packet, key)), selected)
    counts = {key: sum(item[key]["covered"] for item in cases.values())
              for key in ("frozen", "combined", "frozen_matched_shape")}
    passed = counts["combined"] >= 5 and counts["combined"] > counts["frozen"]
    return h.checkpoint("STAGE1", status="PASS" if passed else "POWER_STOP", selected=selected, counts=counts,
                        cases=cases, shuffles=pin(OUT / "SHUFFLES.json"), freeze=pin(freeze_path))


def main(phase):
    run.configure()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    run.stage("STAGE1", 4200)
    seeds = read(OUT / "SEEDS.json")
    practice, books = source()
    if phase == "develop":
        soundness(seeds, practice, books)
        development(seeds, practice, books)
    elif phase == "holdout":
        holdout(seeds, practice, books)
    else:
        raise ValueError(phase)


if __name__ == "__main__":
    main(*sys.argv[1:])
