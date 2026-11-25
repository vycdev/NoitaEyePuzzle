"""Fit opened practice banks, then run and grade the pushed holdout protocol."""

from collections import Counter
import subprocess
import sys
from time import process_time
from unittest.mock import patch

import numpy as np

from ft1578_runtime import ROOT, awake, free_disk, pin, read, verify, write
import ho1783_run as h
from jr1787_stage0 import TAGS, prefix
from jl1778_data import document_hash
from jl1778_outer import reset_contradiction
from nj1775_model import bank as draw_bank
from sp1788_stage1 import shuffle

from js1789_audit import SameRows, fill
from js1789_fit import Objective, packed
from js1789_replay import OUT, SITE, WORK, assert_pushed, seed, setup, stage

LIB = WORK / "assets/js1789.dylib"
SOURCE = ("js1789_replay.py", "js1789_run.py", "js1789_worker.py", "js1789_fit.py",
          "js1789_audit.py", "js1789_score.cpp", "js1789_moves.cpp")
RULE = dict(search_seed=1789061, orders=14, beam_width=512, seeds=10, rounds=2, repair_width=4,
            weak_seeds=5, weak_width=7, weak_beam=3000, pair_pool=12288, combined_seeds=6,
            combined_neighbors=112, bank_cap=65536, path_weight=1.0, fit_cpu=220, null_fit_cpu=480)
TOL = 1e-8


def compile_native():
    free_disk()
    command = ["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror", "-ffp-contract=off",
               "-dynamiclib", "scripts/js1789_score.cpp", "scripts/js1789_moves.cpp", "-o", str(LIB)]
    subprocess.run(command, check=True, timeout=60)
    return dict(command=command, library=pin(LIB))


def archived_cases():
    seeds = read(SITE / "SEEDS.json")
    return (*TAGS, *seeds["groups"]["dev"], *seeds["groups"]["holdout"])


def packet_for(tag):
    return read(WORK / "inputs" / f"{tag}.packet.json")


def key_for(tag):
    return read(WORK / "inputs" / f"{tag}.key.json")


def caps(tag, supplied, rule_file, *, independent=False, start=None):
    source = WORK / "inputs" / f"{tag}.fit-input.json"
    out = WORK / "workers" / f"{tag}.banks.json"
    data = dict(packet=supplied, independent=independent)
    if start is not None:
        data["start"] = list(start)
    write(source, data)
    out.unlink(missing_ok=True)
    rule = read(rule_file)
    cap = rule.get("null_fit_cpu", rule["fit_cpu"]) if independent else rule["fit_cpu"]
    timing = h.simple_worker(tag + "-fit", "joint-fit", cap, source, out, rule_file)
    print(tag, timing["status"], "CPU", round(timing["cpu_seconds"], 2), flush=True)
    return dict(input=pin(source), output=pin(out) if out.exists() else None, timing=timing)


def result(receipt):
    if receipt["output"] is None:
        return dict(status=receipt["timing"]["status"], banks=[])
    return read(ROOT / verify(receipt["output"])["path"])


def rotated(packet, anchor):
    return [(s - packet["sites"][anchor]) % 83 for s in packet["sites"]]


def compare(packet, key, receipt):
    data = result(receipt)
    if data["status"] != "RANKED":
        return dict(status=data["status"], coverage=False, timing=receipt["timing"]["cpu_seconds"])
    started = process_time()
    used, anchor = data["used"], data["anchor"]
    true = rotated(packet, anchor)
    target = [true[x] for x in used]
    supplied = prefix(packet, h.CUTS)
    counts = Counter(x for row in supplied["crib"] for x in row)
    full_count = Counter(x for row in packet["crib"] for x in row)
    variants = SameRows(packet, key, anchor)
    assert variants.test(true)
    hidden_only = sorted(set(full_count) - counts.keys())
    obj = Objective(supplied, LIB)
    try:
        truth = packed([target])
        hard, pair = obj.pair(truth)
        correction, locals_ = obj.path(truth, by_letter=True)
        assert hard[0] == 0
        truth_score = float(pair[0] + correction[0])
    finally:
        obj.close()
    ranked_rows = data["banks"]
    assert len({bytes(row[0]) for row in ranked_rows}) == len(ranked_rows) <= 65536
    assert ranked_rows == sorted(ranked_rows, key=lambda row: (-round(row[3], 10), row[0]))
    first_sites, best_pair, best_path, best = ranked_rows[0]
    rank = next((i for i, row in enumerate(ranked_rows, 1) if row[0] == target), None)
    best_bank = fill(first_sites, used, packet["a"])
    changed = [dict(letter=x, prefix_count=counts[x], total_count=full_count[x], planted=true[x], best=best_bank[x])
               for x in full_count if best_bank[x] != true[x]]
    changed.sort(key=lambda row: (row["prefix_count"], row["letter"]))
    best_witness = variants.test(best_bank, replay=True)
    if abs(best - truth_score) <= TOL:
        # The identical used bank is a hit, rather than a competing tie.
        split = "TRUTH_TOP" if first_sites == target else "WALL_TIE"
    else:
        split = "WALL_HIGHER" if best > truth_score else "SEARCH_FAILURE"
    certified_rank = None
    certified_witness = None
    full_rank = rank
    if full_rank is not None and hidden_only:
        completed = fill(target, used, packet["a"])
        if any(completed[x] != true[x] for x in hidden_only):
            full_rank = None
    # Exact full agreement beats any score-based shortcut. Early abort on a
    # same-row conflict keeps verifying the whole list cheap.
    for i, (sites, *_score) in enumerate(ranked_rows, 1):
        if full_rank is not None and i >= full_rank:
            break
        # Tests only used letters. Fill once the prefix of the witness agrees.
        candidate = fill(sites, used, packet["a"]) if hidden_only else dict(zip(used, sites, strict=True))
        if variants.test(candidate):
            if not isinstance(candidate, list):
                candidate = fill(sites, used, packet["a"])
            certified_rank = i
            certified_witness = variants.test(candidate, replay=True)
            assert certified_witness
            break
    return dict(status="RANKED", anchor=anchor, used=used, prefix_exact_rank=rank, full_exact_rank=full_rank,
                equivalent_rank=certified_rank, equivalence=certified_witness, coverage=bool(full_rank or certified_rank),
                hidden_only=[dict(letter=x, suffix_count=full_count[x]) for x in hidden_only],
                best_score=best, best_pair=best_pair, best_path=best_path, best_changed=changed,
                best_full_replay=best_witness if changed else None, truth_score=truth_score,
                true_pair=float(pair[0]), true_path=float(correction[0]),
                split=split, score_gap=best - truth_score, candidates=len(ranked_rows), work=data["work"],
                best_used_sites=first_sites, true_used_sites=target,
                timing=receipt["timing"]["cpu_seconds"], grade_cpu=process_time() - started)


def null_grade(packet, receipt, tag):
    data = result(receipt)
    supplied = prefix(packet, h.CUTS)
    witness = reset_contradiction(supplied)
    if data["status"] != "RANKED":
        return dict(status=data["status"], witness=witness, leakage=None,
                    timing=receipt["timing"]["cpu_seconds"])
    counts, anchor = data["used"], data["anchor"]
    origin = counts.index(anchor)
    truth = rotated(packet, anchor)
    matches = [[truth[x] for x in counts] == row[0] for row in data["banks"]]
    rank = next((i for i, match in enumerate(matches, 1) if match), None)
    sites = [set() for _ in counts]
    for row, *_ in data["banks"]:
        for i, p in enumerate(row):
            if len(sites[i]) < 4:
                sites[i].add(p)
    def statistic(bank):
        s = bank[anchor]
        return sum((bank[x] - s) % 83 in sites[i] for i, x in enumerate(counts) if i != origin)
    observed = statistic(packet["sites"])
    reference = Counter(statistic(draw_bank("no-adjacent", seed(f"{tag}/sham/{i}"))) for i in range(999))
    p = (1 + sum(n for score, n in reference.items() if score >= observed)) / 1000
    top32 = max(sum(a == truth[x] for x, a in zip(counts, row[0], strict=True)) - 1
                for row in data["banks"][:32])
    return dict(status="RANKED", witness=witness, leakage=rank is not None or p <= .025,
                exact_rank=rank, top4_projected_matches=observed, max_top32_bank_matches=top32,
                eligible=len(counts) - 1, sham_counts=dict(reference), upper_p=p,
                candidates=len(data["banks"]), timing=receipt["timing"]["cpu_seconds"])


def wrong_start(packet, summary):
    supplied = prefix(packet, h.CUTS)
    obj = Objective(supplied, LIB)
    try:
        true = bytes(summary["true_used_sites"])
        found = obj.neighbors(true, (), 1, local=False)
        options = [(bytes(row), i) for i, row in enumerate(found)
                   if 3 <= sum(p != q for p, q in zip(row, true, strict=True)) <= 12]
        if not options:
            options = [(bytes(row), i) for i, row in enumerate(found)]
        if not options:
            return None
        _, values = obj.pair(found)
        return min(options, key=lambda item: (-round(float(values[item[1]]), 10), item[0]))[0]
    finally:
        obj.close()



def wrong_offset_control(tag, packet, comparison, rule_path):
    wrong = wrong_start(packet, comparison)
    if wrong is None:
        return dict(status="NO_LEGAL_BLOCK_SHIFT")
    control = caps(tag + "-wrong-offset", prefix(packet, h.CUTS), rule_path, start=wrong)
    outcome = result(control)
    bands = outcome["banks"]
    truth = comparison["true_used_sites"]
    start_score = next((row[3] for row in bands if row[0] == list(wrong)), None)
    end_score = bands[0][3] if bands else None
    return dict(start=list(wrong), shifted=sum(p != q for p, q in zip(wrong, truth, strict=True)),
                start_score=start_score, end_score=end_score,
                escaped=bool(start_score is not None and end_score > start_score + TOL),
                recovered_top=bool(bands and bands[0][0] == truth),
                cpu_seconds=control["timing"]["cpu_seconds"], evidence=control)

def checked_audit(rule_path):
    archive = {}
    for tag in archived_cases():
        packet = packet_for(tag)
        supplied = prefix(packet, h.CUTS)
        anchor = min(Counter(x for row in supplied["crib"] for x in row).items(), key=lambda p: (-p[1], p[0]))[0]
        truth = rotated(packet, anchor)
        altered = truth.copy()
        altered[0], altered[1] = altered[1], altered[0]
        archive[tag] = dict(packet=supplied, true_sites=truth, alternatives=[altered])
    target = WORK / "inputs/audit.json"
    output = OUT / "CORRECTNESS.json"
    write(target, archive)
    output.unlink(missing_ok=True)
    timing = h.simple_worker("audit", "audit", 160, LIB, target, output, rule_path)
    assert read(output)["status"] == "PASS", timing


def development(limit=None):
    stage("STAGE1_AUDIT" if limit == "audit" else "STAGE1_DEVELOPMENT")
    assert_pushed("SEEDS.json")
    build = compile_native()
    rule_path = WORK / "inputs/development-rule.json"
    write(rule_path, RULE)
    if limit is None or limit == "audit":
        checked_audit(rule_path)
    if limit == "audit":
        return
    summary = {}
    tags = archived_cases() if limit is None else (limit,)
    for tag in tags:
        h.require_time(120)
        packet = packet_for(tag)
        receipt = caps(tag, prefix(packet, h.CUTS), rule_path)
        row = compare(packet, key_for(tag), receipt)
        print(tag, row.get("split"), "rank", row.get("full_exact_rank"),
              "score gap", round(row.get("score_gap", 0), 4), flush=True)
        row["bank_list"] = receipt
        if row.get("split") == "TRUTH_TOP":
            row["wrong_start"] = wrong_offset_control(tag, packet, row, rule_path)
        summary[tag] = row
        h.checkpoint("DEVELOPMENT" if limit is None else "TRIAL", status="COMPLETE" if len(summary) == len(tags) else "RUNNING",
                     build=build, rule=RULE, cases=summary)
    if limit is not None:
        return
    controls = {}
    for tag in ("shuffle-en", "shuffle-fi"):
        packet = packet_for(tag)
        supplied = prefix(packet, h.CUTS)
        assert reset_contradiction(supplied)
        receipt = caps(tag + "-old-null", supplied, rule_path, independent=True)
        controls[tag] = null_grade(packet, receipt, tag) | {"bank_list": receipt}
    h.checkpoint("DEVELOPMENT_SHUFFLES", status="COMPLETE", cases=controls)


def recheck_controls():
    stage("DEVELOPMENT_NULL_RETRY")
    target = OUT / "DEVELOPMENT_SHUFFLES.json"
    previous = read(target)
    cases = previous["cases"]
    initial = {tag: row["bank_list"] for tag, row in cases.items()}
    rule_path = WORK / "inputs/development-rule.json"
    write(rule_path, RULE)
    for tag, row in list(cases.items()):
        if row["status"] == "RANKED":
            continue
        assert row["status"] == "CPU_CAP", (tag, row)
        packet = packet_for(tag)
        receipt = caps(tag + "-extended-null", prefix(packet, h.CUTS), rule_path, independent=True)
        cases[tag] = null_grade(packet, receipt, tag) | {"bank_list": receipt}
        h.checkpoint("DEVELOPMENT_SHUFFLES", status="COMPLETE", cases=cases, initial=initial,
                     retry_reason="The archived shuffle diagnostic reached its original CPU timer before "
                                  "scoring the frozen-size list. Controls use the longer timer with identical "
                                  "search and scoring settings.")


def freeze():
    stage("STAGE1_FREEZE")
    assert read(OUT / "DEVELOPMENT.json")["status"] == "COMPLETE"
    assert read(OUT / "DEVELOPMENT_SHUFFLES.json")["status"] == "COMPLETE"
    assert read(OUT / "CORRECTNESS.json")["status"] == "PASS"
    upstream = read(SITE / "POWER_FREEZE.json")
    assert RULE["path_weight"] == upstream["selected"]["weight"]
    h.checkpoint("POWER_FREEZE", status="FROZEN_BEFORE_HOLDOUT", selected=RULE, cuts=h.CUTS,
                 source_pins=[pin(ROOT / "scripts" / s) for s in SOURCE],
                 development=pin(OUT / "DEVELOPMENT.json"),
                 development_shuffles=pin(OUT / "DEVELOPMENT_SHUFFLES.json"),
                 correctness=pin(OUT / "CORRECTNESS.json"),
                 prior_scorers=upstream["source_pins"] + [pin(ROOT / "scripts/jl1778_signal.py")],
                 draw_dependencies=[pin(ROOT / "scripts" / s) for s in
                                    ("lr1776_data.py", "nj1775_model.py", "el1774_model.py")],
                 stage0=pin(OUT / "STAGE0.json"), seeds=pin(OUT / "SEEDS.json"),
                 score="Hard zero-update constraints, then frozen pair log-support plus weight 1.0 times the sum of "
                       "1788 withheld-letter path corrections. Count same-letter paths once and cross-letter paths "
                       "half under each endpoint's withheld score.",
                 scope="Search the 840 supplied letters only. Also report full-text used-site coverage with deterministic "
                       "cyclically non-adjacent fillers. Full-text exact or independently same-row replay controls "
                       "the gate. Rotation fixes the most frequent supplied letter at site zero.",
                 controls="Reset contradiction means keyless. Diagnostic ranks use within-message pair evidence as in "
                          "1788. Fail leakage if the true bank appears anywhere in the ranked list or projected "
                          "non-anchor top-four overlap has plus-one p <= .025 versus 999 random legal banks. "
                          "Require escape from deliberately shifted starts on cases ranking the truth first.",
                 gate=dict(covered=5, holdouts=6, prior=2, bank_cap=65536, shuffle_leakage=False),
                 rank_tie="Descending objective rounded to 10 decimals, then lexicographic used-site tuple.",
                 certification="Replay all nine messages with the rotated planted move rows and an independently "
                               "completed legal reset. Track objective walls separately from replay equivalence.")


def holdout_rule():
    rev = assert_pushed("POWER_FREEZE.json")
    rule = read(OUT / "POWER_FREEZE.json")
    for spec in (*rule["source_pins"], *rule["prior_scorers"], *rule["draw_dependencies"],
                 rule["seeds"], rule["stage0"], rule["development_shuffles"]):
        verify(spec)
    assert rule["status"] == "FROZEN_BEFORE_HOLDOUT"
    return rule, rev


def historical_block_start():
    stage("BLOCK_CONTROL")
    tag = "hold-fi-2"
    old = read(SITE / "STAGE1.json")["cases"][tag]
    current = read(OUT / "DEVELOPMENT.json")["cases"][tag]
    assert old["meta"]["anchor"] == current["anchor"]
    bank = [old["rows"][str(x)]["fitted_site"] for x in current["used"]]
    actual = current["true_used_sites"]
    offsets = Counter((left - right) % 83 for left, right in zip(bank, actual, strict=True))
    assert offsets[11] == 12
    receipt = caps("hold-fi-2-sitepath-start", prefix(packet_for(tag), h.CUTS),
                   WORK / "inputs/development-rule.json", start=bank)
    ranked = result(receipt)["banks"]
    exact = next((i for i, row in enumerate(ranked, 1) if row[0] == actual), None)
    start_score = next((row[3] for row in ranked if row[0] == bank), None)
    h.checkpoint("BLOCK_CONTROL", status="COMPLETE", older_offset_counts=dict(offsets),
                 recovered_rank=exact, old_start=bank, start_score=start_score,
                 end_score=ranked[0][3] if ranked else None, bank_list=receipt)


def answer_path(tag):
    return WORK / "evaluator" / f"{tag}.json"


def prep_holdouts():
    rule = read(OUT / "SEEDS.json")
    old = read(ROOT / "results/handoff_1783_20261125/FREEZE.json")
    practice, books = h.practice(old["books"])
    vault = WORK / "evaluator"
    vault.mkdir(mode=0o700, exist_ok=True)
    draws, solver = {}, {}
    packets = {}
    texts = {document_hash(packet_for(tag)["crib"]) for tag in archived_cases()}
    with patch.object(h.plants, "seed", seed):
        for tag in rule["holdouts"]:
            h.require_time(120)
            lang = tag.split("-")[1]
            packet, key, info = h.plants.draw(practice, books[lang], rule["law"], rule["layout"], tag)
            i = info["attempts"] - 1
            spec = rule["cases"][tag]
            assert (info["seed"], info["reader_seed"], info["key_seed"]) == (
                spec["prose"], spec["layout"][i], spec["key"][i])
            text_hash = document_hash(packet["crib"])
            assert text_hash not in texts, tag
            texts.add(text_hash)
            eval_file = answer_path(tag)
            write(eval_file, dict(packet=packet, key=key, draw=info))
            draws[tag] = dict(answer=pin(eval_file), first_zero_double_draw=i + 1,
                              letters=info["replay"]["letters"], messages=info["replay"]["messages"])
            eval_file.chmod(0)
            packets[tag] = packet
            solver[tag] = prefix(packet, h.CUTS)
    for tag, spec in rule["shuffles"].items():
        packet = shuffle(packets[spec["parent"]], spec["seed"])
        assert packet["sites"] == packets[spec["parent"]]["sites"]
        eval_file = answer_path(tag)
        write(eval_file, dict(packet=packet))
        draws[tag] = dict(answer=pin(eval_file), parent=spec["parent"])
        eval_file.chmod(0)
        solver[tag] = prefix(packet, h.CUTS)
    return draws, solver


def unseal(tag, receipt):
    path = answer_path(tag)
    path.chmod(0o400)
    try:
        return read(ROOT / verify(receipt["answer"], path)["path"])
    finally:
        path.chmod(0)


def fit_holdouts(mode=None):
    stage("STAGE1_HOLDOUT")
    rule, freeze_rev = holdout_rule()
    existing = read(OUT / "HOLDOUT_SEALS.json")
    if mode == "replay":
        assert existing is not None
        assert_pushed("HOLDOUT_SEALS.json")
    else:
        assert mode is None and existing is None, "Holdout outputs are already sealed"
    build = compile_native()
    verify(read(OUT / "DEVELOPMENT.json")["build"]["library"], LIB)
    draw, solver = prep_holdouts()
    phases = {}
    rule_path = WORK / "inputs/holdout-rule.json"
    write(rule_path, rule["selected"])
    for tag, packet in solver.items():
        h.require_time(120)
        phases[tag] = caps(tag, packet, rule_path, independent=tag.startswith("fresh-shuffle-"))
    if mode == "replay":
        assert draw == existing["draws"], "Regenerated packets differ"
        for tag, receipt in phases.items():
            expected = existing["lists"][tag]["output"]
            if expected is None:
                assert receipt["output"] is None
            else:
                verify(expected)
        write(WORK / "HOLDOUT_REPLAY.json", dict(status="MATCH", cases=list(phases)))
        return
    h.checkpoint("HOLDOUT_SEALS", status="SEALED_BEFORE_GRADING", freeze_origin=freeze_rev,
                 freeze=pin(OUT / "POWER_FREEZE.json"), build=build, draws=draw, lists=phases,
                 evaluator_access="Worker received only ciphertext-prefix and supplied-letter arrays; "
                                  "answer files were mode 000 throughout each fit. Separate evaluator path, same user.")


def grade_holdouts():
    stage("STAGE1_GRADE")
    rule, _ = holdout_rule()
    seal_rev = assert_pushed("HOLDOUT_SEALS.json")
    seal = read(OUT / "HOLDOUT_SEALS.json")
    assert seal["status"] == "SEALED_BEFORE_GRADING"
    verify(seal["freeze"])
    for receipt in seal["lists"].values():
        if receipt["output"] is not None:
            verify(receipt["output"])
    cases, controls = {}, {}
    rule_path = WORK / "inputs/holdout-rule.json"
    assert read(rule_path) == rule["selected"]
    for tag, receipt in seal["lists"].items():
        opened = unseal(tag, seal["draws"][tag])
        if tag.startswith("fresh-shuffle-"):
            controls[tag] = null_grade(opened["packet"], receipt, tag)
        else:
            cases[tag] = compare(opened["packet"], opened["key"], receipt)
            if cases[tag].get("split") == "TRUTH_TOP":
                cases[tag]["wrong_start"] = wrong_offset_control(tag, opened["packet"], cases[tag], rule_path)
        print(tag, cases[tag].get("full_exact_rank") if tag in cases else controls[tag], flush=True)
    primary = sum(row["coverage"] for row in cases.values())
    prefix_coverage = sum(bool(row.get("prefix_exact_rank")) for row in cases.values())
    old_controls = read(OUT / "DEVELOPMENT_SHUFFLES.json")["cases"]
    development_rows = read(OUT / "DEVELOPMENT.json")["cases"]
    starts = [row["wrong_start"] for row in (*development_rows.values(), *cases.values())
              if "wrong_start" in row]
    escapes = sum(item.get("escaped", False) for item in starts)
    status = "PASS" if primary >= rule["gate"]["covered"] else "POWER_STOP"
    if escapes != len(starts):
        status = "OFFSET_CONTROL_STOP"
    if any(row["leakage"] is not False for row in (*old_controls.values(), *controls.values())):
        status = "SHUFFLE_STOP"
    h.checkpoint("STAGE1", status=status, covered=primary, prefix_exact=prefix_coverage,
                 required=rule["gate"]["covered"], historical_coverage=rule["gate"]["prior"],
                 wrong_offsets=dict(escaped=escapes, tested=len(starts)),
                 cases=cases, shuffles=controls, seals=pin(OUT / "HOLDOUT_SEALS.json"), seal_origin=seal_rev)


def main():
    setup()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    phase = sys.argv[1]
    if phase == "develop":
        development(*sys.argv[2:])
    elif phase == "freeze":
        freeze()
    elif phase == "block-control":
        historical_block_start()
    elif phase == "recheck-controls":
        recheck_controls()
    elif phase == "fit-holdouts":
        fit_holdouts(*sys.argv[2:])
    elif phase == "grade-holdouts":
        grade_holdouts()
    else:
        raise ValueError(phase)


if __name__ == "__main__":
    main()
