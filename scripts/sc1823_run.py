"""Run the supplied-site W4 core-shrinking pilot on pinned synthetic decks."""

from collections import Counter
import os
from pathlib import Path
from statistics import median
import subprocess
import sys
from time import process_time, sleep
from unittest.mock import patch

from ft1578_runtime import ROOT, Child, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
from rl1819_run import ARCHIVES, FREEZE, MISSES, REGRESSIONS, SHUFFLES
from sc1823_core import CAPPED, PROOF_SECONDS, REFUTED, PrefixGraph, Prover, Scope, build, rank, shrink

WORK = ROOT / "generated/shrinkcore_1823"
OUT = ROOT / "results/shrinkcore_1823_20261126"
RELEASE = ROOT / "results/release720_1819_20261126"
LANGUAGE = ROOT / "results/langrank_1821_20261126"
PREFIX_ASSETS = ROOT / "generated/lazysuffix_1812/assets"
PLANTS = (*MISSES, *REGRESSIONS)
PANEL = (*PLANTS, *SHUFFLES)
CAPS = (1500, 3000, 4500, 3600)


def checked(spec):
    return ROOT / verify(spec)["path"]


def check_clock(end):
    if awake() >= end:
        raise TimeoutError("stage awake deadline reached")


def checkpoint(name, **values):
    start = read(OUT / "START.json")
    elapsed = awake() - start["start_awake"]
    write(OUT / f"{name}.json", dict(utc=utc(), awake_seconds=round(elapsed, 3),
                                   remaining_awake_seconds=round(start["hard_awake_seconds"] - elapsed, 3),
                                   **values))
    print(name, values.get("status"), round(elapsed, 3), flush=True)


def begin(stage):
    start = read(OUT / "START.json")
    name = f"STAGE{stage}_START"
    prior = read(OUT / f"{name}.json")
    if prior:
        end = prior["deadline_awake"]
    else:
        end = min(awake() + CAPS[stage], start["start_awake"] + start["hard_awake_seconds"])
        checkpoint(name, status="RUNNING", deadline_awake=end, cap_awake_seconds=CAPS[stage],
                   disk_free_bytes=free_disk())
    check_clock(end)
    return end


def pinned_git(*arguments):
    free_disk()
    return subprocess.run(["git", *arguments], cwd=ROOT, check=True, capture_output=True,
                          text=True, timeout=60).stdout


def precheck():
    from lw1780_layout import check_packet, physical
    from wr1784_rule import bans, row_legal

    end = begin(0)
    release = read(RELEASE / "INPUTS.json")
    language = read(LANGUAGE / "PINS.json")
    assert checked(language["inherited_inputs"]) == RELEASE / "INPUTS.json"
    checked(release["reader_freeze"])
    frozen = read(FREEZE)
    code = {x["path"]: x for x in frozen["code"] + frozen["inherited_code"]}
    for spec in code.values():
        checked(spec)
    assets = {}
    for spec in release["reader_assets"]:
        path = ROOT / spec["path"]
        assets[path.name] = verify(spec, path if path.is_file() else PREFIX_ASSETS / path.name)
    for name, revision in {"reader": "5abe84da8", "release": "45972d175", "suffix": "0792cc676"}.items():
        pinned_git("merge-base", "--is-ancestor", revision, "HEAD")
        if name == "reader":
            continue
        rule = RELEASE / "RANKED_RULE.json" if name == "release" else LANGUAGE / "PILOT_RULE.json"
        for spec in read(rule)["code"]:
            checked(spec)
    ranking = read(LANGUAGE / "RANK_SEAL.json")["scores"]
    decisions = read(RELEASE / "RANKED_DECISIONS.json")["decisions"]
    assert set(ranking) == set(PLANTS) and set(decisions) == set(PANEL)
    for spec in (*ranking.values(), *decisions.values()):
        checked(spec)

    replays = {}
    for tag in PANEL:
        check_clock(end)
        item = release["cases"][tag]
        packet, proposal = [read(checked(item[field])) for field in ("packet", "guess")]
        check_packet(packet)
        checked(item["root"])
        known_bans = bans(packet["crib"], packet["ciphertext"], packet["a"])
        assert sorted(proposal["q"]) == list(range(packet["n"]))
        assert all(row_legal(row, x, packet["sites"], packet["n"], known_bans[x])
                   for x, row in enumerate(proposal["T"]))
        if tag in SHUFFLES:
            prior = release["cases"][SHUFFLES[tag]]
            original = read(checked(prior["packet"]))
            assert all(packet[key] == original[key] for key in ("crib", "sites", "names", "moves"))
            assert packet["ciphertext"] != original["ciphertext"]
            for crib, shuffled, original_line in zip(packet["crib"], packet["ciphertext"],
                                                      original["ciphertext"], strict=True):
                cut = sum(x is not None for x in crib)
                assert shuffled[:cut] == original_line[:cut]
                assert Counter(shuffled[cut:]) == Counter(original_line[cut:])
        else:
            archive, column, label = ARCHIVES[tag]
            assert read(ROOT / f"results/{archive}.json")[column][label] == item["answer"]
            replays[tag] = physical(packet, read(checked(item["answer"])), frozen_law=False)

    checkpoint("PINS", status="PASS", origin=pinned_git("rev-parse", "origin/main").strip(),
               reviewed_reader="5abe84da8", frozen_code_count=len(code), assets=assets,
               reader_freeze=release["reader_freeze"], conflict_code=read(RELEASE / "RANKED_RULE.json")["code"],
               scorer_code=read(LANGUAGE / "PILOT_RULE.json")["code"], decisions=decisions, ranks=ranking,
               input_manifest=pin(RELEASE / "INPUTS.json"), scorer_manifest=pin(LANGUAGE / "PINS.json"),
               rank_seal=pin(LANGUAGE / "RANK_SEAL.json"), model_receipt=pin(LANGUAGE / "MODELS.json"),
               maps_examined=[pin(ROOT / "notes/IDEAS.md"), pin(ROOT / "data/research-map.json")],
               replays=replays, matched_shuffle_prefixes=len(SHUFFLES))
    return replays, assets


def shuffle_assets():
    import lr1821_run
    import lr1821_sources
    from ps1648_selector import load_model, train

    models = read(LANGUAGE / "MODELS.json")
    english = {spec["work"]: spec for spec in models["training_sources"] if "work" in spec}
    for spec in english.values():
        verify(spec["raw"], WORK / Path(spec["raw"]["path"]).name)
    with patch.object(lr1821_sources, "WORK", WORK):
        texts = [values for values, _ in lr1821_sources.english()]
    assert sum(map(len, texts)) == models["models"]["en"]["training_letters"]
    counts = WORK / "model_en.ngram.gz"
    table = WORK / "order4_en.bin"
    train(texts, counts)
    load_model(counts)[4].astype("<f8", copy=False).tofile(table)
    exact_table = verify(models["models"]["en"]["table"], table)
    with patch.object(lr1821_run, "WORK", WORK):
        decoder = lr1821_run.make_decoder()
    return dict(decoder=pin(decoder), table=exact_table, counts=pin(counts),
                public_sources=[verify(x["raw"], WORK / Path(x["raw"]["path"]).name) for x in english.values()])


def stage0():
    from sc1823_checks import tail_checks, tiny_checks

    end = begin(0)
    replays, assets = precheck()
    proof = build(checked(assets["sound-root.cpp"]), WORK)
    checks = tiny_checks(proof, end)
    tail_controls = tail_checks(proof, end)
    replay_checks = {}
    for tag in PLANTS:
        item = read(RELEASE / "INPUTS.json")["cases"][tag]
        packet, truth = [read(checked(item[x])) for x in ("packet", "answer")]
        graph = PrefixGraph(packet, truth["T"])
        prover = Prover(proof, graph, end)
        verdict = prover(Scope(graph.cells, frozenset(item["common"])))
        assert verdict != REFUTED
        replay_checks[tag] = verdict
    model = shuffle_assets()
    check_clock(end)
    checkpoint("STAGE0", status="PASS", proof_library=pin(proof), shuffle_assets=model,
               physical_messages=sum(row["messages"] for row in replays.values()),
               planted_pin_propagation=replay_checks, exhaustive=checks, tail_controls=tail_controls,
               ledger_verdict="Same deletion principle as earlier pin-only work, new deletion of individual crib reads.")


def proof_case(tag, config, deadline, output):
    from lr1821_rank import score_case
    import numpy as np

    inputs = read(config)
    item, conflicts = inputs["input"], inputs["conflicts"]
    started = process_time()
    packet, proposal = [read(checked(item[key])) for key in ("packet", "guess")]
    graph = PrefixGraph(packet, proposal["T"])
    native = Prover(checked(inputs["library"]), graph, deadline)
    records, cores = [], []
    for pins in conflicts:
        assert set(pins) <= set(item["common"])
        before = native.counts.copy()
        status, core, deletions = shrink(native, Scope(graph.cells, frozenset(pins)))
        row = dict(original_pins=pins, initial=status, subproofs=dict(native.counts - before))
        if core is not None:
            cores.append(core)
            row.update(cells=sorted(core.cells), pins=sorted(core.pins),
                       deletion_checks=dict(Counter(deletions.values())),
                       capped_deletions=[list(assumption) for assumption, verdict in deletions.items()
                                         if verdict == CAPPED])
        records.append(row)
        write(output, dict(tag=tag, status="RUNNING", records=records, prefix_cells=len(graph.cells),
                           proof_queries=dict(native.counts)))

    score_start = process_time()
    if "archived_rank" in inputs:
        score = read(checked(inputs["archived_rank"]))
    else:
        model = inputs["shuffle_assets"]
        table = np.fromfile(checked(model["table"]), dtype="<f8").tolist()
        score = score_case(tag, item, inputs["menus"], checked(model["decoder"]), table, deadline)
    language = {int(row): evidence["language"]["gain"] for row, evidence in score["rows"].items()}
    ranks = rank(item["common"], cores, language)
    write(output, dict(tag=tag, status="COMPLETE", records=records, prefix_cells=len(graph.cells),
                       proof_queries=dict(native.counts), distinct_cores=len(set(cores)),
                       cpu_seconds=round(process_time() - started, 6),
                       scorer_cpu_seconds=round(process_time() - score_start, 6), ranks=ranks))


def run_proofs(configs, end):
    queue = iter(configs.items())
    active, finished = {}, {}
    try:
        while len(finished) < len(configs):
            while len(active) < 2 and awake() + 1 < end:
                entry = next(queue, None)
                if entry is None:
                    break
                tag, config = entry
                request = WORK / f"{tag}.scope.json"
                write(request, config)
                output = WORK / f"{tag}.core.json"
                worker = Child("sc1823_run.py", ("proof", tag, request, end - 1, output),
                               WORK / f"{tag}.log", end - awake())
                active[tag] = worker, output
            if not active:
                break
            for tag, (worker, output) in list(active.items()):
                timing = worker.poll("stage_time" if awake() >= end else None)
                if timing is None:
                    continue
                del active[tag]
                result = read(output) or {}
                status = result.get("status")
                if status != "COMPLETE":
                    status = "AWAKE_CAP" if timing["watchdog"] in {"stage_time", "time"} or awake() >= end - 2 else "ERROR"
                assert timing["peak_sampled_threads"] <= 1, timing
                finished[tag] = result | dict(status=status, timing=timing)
                checkpoint(f"CORE_{tag}", **finished[tag])
            if active:
                sleep(.25)
    finally:
        for worker, _ in active.values():
            worker.poll("interrupted")
    return finished


def grade_rank(tag, result, case, baselines):
    source = SHUFFLES.get(tag, tag)
    proposal = read(checked(case["guess"]))
    truth = read(checked(baselines["inputs"][source]["answer"]))
    wrong = [row for row in case["common"] if proposal["T"][row] != truth["T"][row]]
    ranks = {row: result["ranks"]["rows"][str(row)] for row in wrong}
    combined = median(r["rank"] for r in ranks.values()) if ranks else None
    core_only = median(r["core_rank"] for r in ranks.values()) if ranks else None
    historical = baselines["1819"][source]["wrong_row_ranks"]
    old = median(x["rank"] for x in historical) if historical else None
    suffix = baselines["1821"][source]["medians"]["language"]
    return dict(initial_conflicts=len(result["records"]),
                original_row_sizes=[len(x["original_pins"]) for x in result["records"]],
                all_core_sizes=[[len(x["cells"]), len(x["pins"])] for x in result["records"] if "cells" in x],
                distinct_cores=result["distinct_cores"], initial_no_proof=sum(x["initial"] != REFUTED for x in result["records"]),
                unresolved_deletions=sum(len(x.get("capped_deletions", ())) for x in result["records"]),
                proof_queries=result["proof_queries"], ranks=ranks, combined_median=combined,
                core_only_median=core_only, parent_1819_median=old, parent_1821_median=suffix,
                cpu_seconds=result["timing"]["cpu_seconds"])


def stage1():
    end = begin(1)
    preflight = read(OUT / "STAGE0.json")
    assert preflight["status"] == "PASS"
    pins = read(OUT / "PINS.json")
    cases = read(checked(pins["input_manifest"]))["cases"]
    all_menus = read(checked(pins["scorer_manifest"]))["archived_proposals"]
    checkpoint("PILOT_RULE", status="FROZEN_BEFORE_RANKING", proof_seconds_per_query=PROOF_SECONDS,
               seed_conflicts="Every distinct conflict in the 1819 sealed reader's final case receipt.",
               deletion="Remove supplied letter/glyph cells and row pins. Known contiguous runs remain linked; "
                        "only clock-zero runs share the reset. Recompute all bans and discard archived masks. "
                        "Where a retained run reaches its hidden end, require the first hidden glyph at a "
                        "reader and transport unions of possible sites through the rest of its ciphertext.",
               ranks="Give every distinct proven core 1/(number of its pinned rows) per member. "
                     "Break equal membership by 1821's language gain. Use midranks and row ID for release order ties.",
               unproved="An unreproduced archived conflict contributes no votes. Keep its archived proof status. "
                        "A cap never licenses a deletion or supplies a proof.",
               controls="Repeat the same procedure on both 1819 suffix glyph shuffles, using the 1821 one-row "
                        "scorer and parents' archived menus. Grade against the parent wrong rows after sealing.",
               archive_rank_threshold="Median rank at most 4 in at least two of three English cases and "
                                      "rank at most 2 for the Finnish 720 wrong move.",
               code=[pin(ROOT / "scripts" / name) for name in
                     ("sc1823_run.py", "sc1823_core.py", "sc1823_native.cpp", "sc1823_checks.py")])
    configs = {}
    for tag in (MISSES[2], MISSES[1], MISSES[0], *SHUFFLES, *REGRESSIONS):
        item = cases[tag]
        previous = read(checked(pins["decisions"][tag]))["reader"]
        config = dict(input={key: item[key] for key in ("packet", "root", "guess", "common")},
                      conflicts=previous["conflicts"], library=preflight["proof_library"])
        if tag in SHUFFLES:
            config.update(menus=all_menus[SHUFFLES[tag]], shuffle_assets=preflight["shuffle_assets"])
        else:
            config["archived_rank"] = pins["ranks"][tag]
        configs[tag] = config
    results = run_proofs(configs, end)
    checkpoint("RANK_SEAL", status="SEALED_BEFORE_RANK_GRADING",
               decisions={tag: pin(OUT / f"CORE_{tag}.json") for tag in results})
    complete = {tag: result for tag, result in results.items() if result["status"] == "COMPLETE"}
    baselines = {"inputs": cases, "1819": read(RELEASE / "STAGE2.json")["cases"],
                 "1821": read(LANGUAGE / "STAGE1.json")["cases"]}
    grades = {tag: grade_rank(tag, row, cases[tag], baselines) for tag, row in complete.items()}
    english = sum(grades[tag]["combined_median"] <= 4 for tag in MISSES if tag in grades)
    finnish = grades.get(REGRESSIONS[1], {}).get("combined_median")
    passed = len(complete) == len(PANEL) and english >= 2 and finnish is not None and finnish <= 2
    checkpoint("STAGE1", status="PASS" if passed else "FAIL" if len(complete) == len(PANEL) else "INCOMPLETE",
               cases=grades, english_cutoffs=english, finnish_720_rank=finnish, exact_reader_runs=0,
               unfinished={tag: results.get(tag, {}).get("status", "AWAKE_CAP_BEFORE_LAUNCH")
                           for tag in set(PANEL) - complete.keys()})
    if not passed:
        checkpoint("STAGE2", status="GATED", reason="Stage 1 did not pass the archived rank criterion.",
                   cases_run=0, reads=0, reader_cpu_seconds=0)
        checkpoint("STAGE3", status="GATED", reason="Stage 2 stayed closed.", decks_drawn=0)


def main():
    environment(WORK / "tmp")
    interruptible()
    action, *args = sys.argv[1:]
    if action == "precheck":
        stage0()
    elif action == "pilot":
        stage1()
    elif action == "proof":
        tag, config, deadline, output = args
        proof_case(tag, Path(config), float(deadline), Path(output))
    else:
        raise ValueError(action)


if __name__ == "__main__":
    main()
