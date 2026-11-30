"""Freeze and run the W4 large-size control, with one worker."""

from itertools import pairwise
import math
from random import Random
import shutil
import sys
from unittest.mock import patch

import cp2106_engine as old
from ft1578_runtime import ROOT, awake, environment, pin, read, verify, write
from jl1966_cases import pattern
from wp2110_base import (ARCHIVE, BUILD, LANE1, OUT, P31, PRACTICE, SIZES, TRUTH, WORK,
                        begin, checkpoint, elapsed, load_input, remaining)
from wp2110_engine import CHECKER, ENGINE, SAT, solve


def preregister():
    assert not (OUT / "PREREG.json").exists()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    code = ("wp2110_base", "wp2110_model", "wp2110_engine", "wp2110_run",
            "cp2106_engine", "cp2106_model", "ft1578_runtime")
    sources = [pin(ROOT / "scripts" / f"{script}.py") for script in code]
    portfolio = verify(read(ARCHIVE / "BUILDS.json")["backend"])
    checkpoint("PREREG", status="FROZEN_BEFORE_STAGE1", engine=ENGINE, sources=sources,
               builds=[pin(file) for file in (SAT, CHECKER, BUILD / "cadical-rel-2.1.3.tar.gz",
                                             BUILD / "lrat-trim.c")],
               upstream={"CaDiCaL": "rel-2.1.3", "LRAT-Trim": "80f22c5 (rel-0.2.0)"},
               input_pins=read(OUT / "STAGE0.json")["packets"],
               solver_options=["--lrat", "--binary", "--seed=0"],
               checker_options=["--forward"], workers=1, crib_cells_per_body=30,
               truth_cap_cpu_s=300, truth_method="Bind the opened, independently replayed "
               "full legal key in the unchanged search formula and require SAT with legal full replay. "
               "Binding is used only for the eight truth-extension calls and the fresh round trip.",
               truth_order=TRUTH, w4_order=[13, 14, 15, 16, 8, 9, 10, 11, 12],
               tree_order=SIZES, max_cpu_per_size=3000, stage1_awake_cap_s=9000,
               schedule="Before each large size, let it use at most 3,000 CPU s, "
               "and at most its equal share of Stage 1 time remaining after reserving 500 s "
               "for the small W4 widths and 400 s for the tree. "
               "If a large size is still open, carry forward the historical checked "
               "small-width results and use the new proofs only for sizes measured again.",
               verdict="KEYLESS requires an independent checked LRAT, WITNESS requires "
               "a legal key physically replaying the full sheet, OPEN records the stopping phase.",
               gate=dict(rule="Only seal after all nine W4 sizes and all nine tree sizes check "
                         "in the successor and ceil(1.25 * new W4 total CPU s) <= 7200. "
                         "Use this proof budget alongside the existing 2400 CPU s reader cap.",
                         proof_cap_ceiling_cpu_s=7200, proof_margin_multiplier=1.25,
                         portfolio_cap_cpu_s=2400, portfolio_backend=portfolio,
                         portfolio_plan=verify(pin(LANE1 / PRACTICE / "PORTFOLIO_PLAN.json")),
                         sizes=list(SIZES), plant_draw="Four fresh public-book plants, two "
                         "English and two Finnish. Independent uniform sizes 8–16 kept opaque.",
                         control_draw="Fresh W4, glyph shuffle and tree-preserving shuffle.",
                         grade="Owner 98% plus legal ciphertext equivalence on at least 3/4 plants. "
                         "Every control size must be proved keyless. Seal outputs before revealing."
                         ),
               witness_followup="Smallest W4 witness size only, at 40 then 50 cells from "
               "the same opened W4 source, 30 minutes total. Inspect only saved opening-tree geometry.",
               open_followup="Do not seal P37. Report the size curve and cap phase.")


def archived_answers():
    p31 = read(LANE1 / P31 / "P31_PACKETS.json")
    answer_path = LANE1 / P31 / "generated/evaluator/answers.json"
    assert pin(answer_path)["sha256"] == p31["evaluator_sha256"]
    answers = read(answer_path)
    retained = {row["path"]: row for row in read(LANE1 / PRACTICE / "RETAINED.json")["files"]}
    for name in TRUTH[4:]:
        path = f"{PRACTICE}/generated/profile/{name}-answer.json"
        verify(retained[path], LANE1 / path)
        answers["answers"][name] = read(LANE1 / path)
    return answers


def opened_witness(packet, answer):
    key = answer["key"]
    n = packet["n"]
    space = packet["reader_count"] - 1
    text = answer["plaintext"]
    prefixes = [row[:len(crib)] for row, crib in zip(text, packet["pattern"], strict=True)]
    crib, labels = pattern(prefixes, space)
    assert crib == packet["pattern"] and packet["ciphertext"] == answer["glyphs"]
    unnamed = sorted(set(range(space)) - labels.keys())
    nameless = sorted(set(range(space)) - set(labels.values()))
    labels.update(zip(unnamed, nameless, strict=True))
    offset = key["sites"][space]
    advance = key["advance"]
    old_sites = [a for a, _ in sorted(labels.items(), key=lambda item: item[1])]
    return dict(q=[key["physical"][(p + offset) * advance % n] for p in range(n)],
                separator_row=[(key["row"][(p + offset) % n] - offset) % n for p in range(n)],
                sites=[(key["sites"][a] - offset) % n for a in old_sites],
                plaintext=[[labels[a] for a in row] for row in text])


def fresh_roundtrip():
    rng = Random(2110)
    n, readers, width = 83, 27, 16
    sites = rng.sample(range(2, 82, 2), readers - 1) + [0]
    source = n - 1
    dest = rng.choice(sorted(set(range(n - 1)) - set(sites)))
    support = [source, dest] + rng.sample(sorted(set(range(n)) - {source, dest}), width - 2)
    pull = list(range(n))
    for p, q in zip(support, support[1:] + support[:1], strict=True):
        pull[q] = p
    reset = rng.sample(range(n), n)
    lengths = [98, 102, 117, 101, 136, 123, 118, 119, 113]
    rows = [[rng.randrange(readers) for _ in range(length)] for length in lengths]
    glyphs = old.inverse_encrypt(rows, reset, pull, sites)
    assert all(a != b for row in glyphs for a, b in pairwise(row))
    packet = dict(ciphertext=glyphs, pattern=[row[:30] for row in rows], n=n, reader_count=readers, width=width)
    witness = dict(q=reset, sites=sites, separator_row=pull, plaintext=rows)
    assert old.verify_key(packet, witness)
    return packet, witness


def verify_truth(deadline):
    begin("SAFETY")
    audit_dir = WORK / "audits"
    audit_dir.mkdir(exist_ok=True)

    def toy_solve(case, directory, cap):
        row = solve(case, directory, cap, deadline, keep=False)
        return dict(row, status="KEY" if row["status"] == "WITNESS" else row["status"],
                    refinements=len(row["rounds"]) - 1)

    def toy_checkpoint(name, **fields):
        return checkpoint("SUCCESSOR_" + name, **fields)

    with patch.multiple(old, WORK=audit_dir, solve=toy_solve, checkpoint=toy_checkpoint):
        old.test_toys()
    shutil.rmtree(audit_dir / "toys")
    answers = archived_answers()["answers"]
    evidence = {}
    fresh_packet, fresh_key = fresh_roundtrip()
    for label in (*TRUTH, "fresh-2110"):
        if label == "fresh-2110":
            packet, key = fresh_packet, fresh_key
        else:
            packet = dict(load_input(label), width=answers[label]["size"])
            key = opened_witness(packet, answers[label])
        directory = audit_dir / label
        directory.mkdir(exist_ok=True)
        write(directory / "key.json", key)
        assert old.verify_key(packet, key)
        row = solve(packet, directory, 300, deadline, keep=False, known_key=key)
        assert row["status"] == "WITNESS", row
        evidence[label] = dict(width=packet["width"], bodies=len(packet["ciphertext"]),
                               characters=sum(map(len, packet["ciphertext"])), cpu_s=row["cpu_s"],
                               checked_cnf_extension=True, physical_replay=True)
        print(label, "true key preserved", row["cpu_s"], flush=True)
    checkpoint("SAFETY", status="PASS", true_widths=8, fresh_sheet=1, toy_sheets=24, evidence=evidence)
    shutil.rmtree(audit_dir)


def measure():
    plan = read(OUT / "PREREG.json")
    correction = read(OUT / "TOY_ADAPTER_CORRECTION.json") or {}
    sources = [correction.get("replacement_source", record) if record["path"] == "scripts/wp2110_run.py"
               else record for record in plan["sources"]]
    for record in [*sources, *plan["builds"], *plan["input_pins"].values()]:
        verify(record)
    original_start = read(OUT / "STAGE1_START.json")
    if original_start:
        begin("STAGE1_RESUMED")
    else:
        begin("STAGE1")
        original_start = read(OUT / "STAGE1_START.json")
    used = elapsed() - original_start["elapsed_awake_s"]
    deadline = awake() + min(plan["stage1_awake_cap_s"] - used, remaining() - 240)
    verify_truth(deadline)
    historical = read(ARCHIVE / "STAGE2.json")["sheets"]["W4"]["rows"]
    outcomes = {"W4": [], "tree-shuffle": []}

    def attempt(label, width, cap, end):
        directory = WORK / "controls" / label / str(width)
        if cap > 0:
            result = solve(dict(load_input(label), width=width), directory, cap, end)
        else:
            result = dict(status="OPEN", width=width, cpu_s=0.0, reason="STAGE1_AWAKE_CAP")
        outcomes[label].append(result)
        write(OUT / "STAGE1_PROGRESS.json", outcomes)
        print(label, width, result["status"], result.get("reason", ""), result["cpu_s"], flush=True)
        return result

    begin("W4_LARGE")
    for index, width in enumerate(plan["w4_order"][:4]):
        now = awake()
        cap = max(0, min(3000, (deadline - now - 900) / (4 - index)))
        attempt("W4", width, cap, deadline - 900)
    checkpoint("W4_LARGE", status="COMPLETE", results=outcomes["W4"])
    begin("W4_SMALL")
    for index, width in enumerate(plan["w4_order"][4:]):
        now = awake()
        cap = max(0, min(3000, (deadline - now - 400) / (5 - index)))
        attempt("W4", width, cap, deadline - 400)
    checkpoint("W4_SMALL", status="COMPLETE", results=outcomes["W4"][4:])
    begin("TREE")
    for index, width in enumerate(plan["tree_order"]):
        now = awake()
        cap = max(0, min(3000, (deadline - now) / (9 - index)))
        attempt("tree-shuffle", width, cap, deadline)
    checkpoint("TREE", status="COMPLETE", results=outcomes["tree-shuffle"])
    sums = {name: sum(row["cpu_s"] for row in rows) for name, rows in outcomes.items()}
    all_keyless = {name: all(row["status"] == "KEYLESS" for row in rows) for name, rows in outcomes.items()}
    checkpoint("STAGE1", status="COMPLETE", sums_cpu_s=sums,
               all_successor_keyless=all_keyless,
               w4_proof_budget_with_margin_cpu_s=math.ceil(1.25 * sums["W4"]) if all_keyless["W4"] else None,
               historical_small_w4=[dict(width=r["width"], status=r["status"], cpu_s=r["cpu_s"])
                                    for r in historical[:5]], outcomes=outcomes)


if __name__ == "__main__":
    environment(WORK / "tmp")
    action, = sys.argv[1:]
    if action == "freeze":
        preregister()
    elif action == "measure":
        measure()
    else:
        raise SystemExit("Use freeze or measure")
