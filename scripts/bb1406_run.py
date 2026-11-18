"""Build and test row banks for opened synthetic 29-card puzzles."""
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from itertools import chain
import math
import os
from pathlib import Path
import random
import shutil
import sys

import bp1400_run as port

ROOT = port.ROOT
G = ROOT / "generated/bb1406"
R = ROOT / "results/bankbuild_1406_20261118"
RB = ROOT / "generated/rb1388"
BF = ROOT / "generated/bf1396"
BP = ROOT / "generated/bp1400"
B2 = ROOT / "results/bank2_1358_20261117"
PR = ROOT / "results/bankport3_1400_20261118"
GUARD = ROOT / "results/guard38_1404_20261118"
TAGS = ("EN_a", "EN_b", "FI0", "FI_b", "FI_c", "EN_c", "gate_null")
read, write, pin, check_pin = port.read, port.write, port.pin, port.check_pin
port.G, port.R, port.HARD_CAP = G, R, 12600
for variable, subdir in (("TMP", "tmp"), ("TEMP", "tmp"), ("TMPDIR", "tmp"),
                         ("XDG_CACHE_HOME", "cache"), ("CLANG_MODULE_CACHE_PATH", "cache")):
    os.environ[variable] = str(G / subdir)
    (G / subdir).mkdir(parents=True, exist_ok=True)
for name in ("inputs", "outputs", "banks"):
    (G / name).mkdir(parents=True, exist_ok=True)

key_context = dict(vars(port), random=random)
port.extract("tq1283_common.py", {"keygen"}, key_context)
port.extract("tq1283_child.py", {"native_input"}, globals())
port.extract("ln1350_run.py", {"prefix"}, globals())
serialize_context = dict(G=G, prefix=prefix)
port.extract("rb1388_run.py", {"serialize"}, serialize_context)
serialize = serialize_context["serialize"]


def checkpoint(stage, **data):
    port.checkpoint(stage, **data)


def model_links():
    for language in ("en", "fi"):
        for stem in ("S", "lm"):
            name = f"{stem}_{language}.bin"
            target = G / name
            if not target.exists():
                target.symlink_to(RB / name)
            assert target.resolve() == RB / name


def known_key(tag, packet):
    if tag == "gate_null":
        return None
    if tag in ("EN_a", "FI0"):
        spec = next(row["answer"] for row in read(B2 / "STAGE0.json")["roundtrips"]
                    if row["tag"] == tag)
    else:
        spec = next(row["answer_seal"] for row in read(B2 / "FRESH_HANDOFF.json")["cases"]
                    if row["tag"] == tag)
    return read(check_pin(spec)), spec


def verify_key(packet, key, plaintext):
    assert port.certificate(packet, key, plaintext)
    assert port.physical(plaintext, key, packet["n"]) == packet["ciphertext"]


def stage0():
    checkpoint("STAGE0_BEGIN")
    reference_path = GUARD / "STAGE4.json"
    reference = read(reference_path)
    assert reference["status"] == "PASS" and reference["exact_candidate_sets_reproduced"] == 12
    for spec in reference["inputs"]:
        path = spec["path"]
        assert path.startswith(("scripts/", "generated/bp1400/", "results/bank2_1358_",
                                "results/bankport3_1400_")), path
        check_pin(spec)
    packet_path = BP / "inputs/EN_c.json"
    packet = read(packet_path)
    case = next(row for row in read(B2 / "FRESH_FREEZE.json")["cases"] if row["tag"] == "EN_c")
    key, _ = key_context["keygen"](case["key_seed"], 29, 27)
    plaintext = port.decrypt(packet["ciphertext"], key, 29)
    verify_key(packet, key, plaintext)
    native = G / "inputs/stage0_EN_c.in"
    native_input(packet, native)
    lm = RB / "lm_en.bin"
    tool = BP / "banks_tool"
    pools = [read(check_pin(row["output"]))["key"] for row in read(PR / "POOLS_EN_c.json")["components"]]
    assert len(pools) == 6 and all(port.legal(key, 29, 27) for key in pools)
    reproduced = []
    for item in read(PR / "BANK_EN_c.json")["pool_union_banks"]:
        count = item["count"]
        pool = check_pin(item["pool"])
        assert list(map(int, pool.read_text().split())) == [
            count, *chain.from_iterable(chain.from_iterable(k["T"] for k in pools[:count]))]
        target = G / "banks" / f"stage0_EN_c_{count}.bank"
        stats = target.with_suffix(".json")
        port.timed([tool, "build", native, lm, pool, target, 2, 1, stats, "-"],
                   f"stage0_build_{count}", 180)
        expected = check_pin(item["bank"])
        assert target.read_bytes() == expected.read_bytes()
        banks = port.bankread(target)
        for row in (14, 17):
            expected_stats = reference["rows"][str(row)]["unions"][count - 1]
            assert expected_stats["restarts"] == count
            assert expected_stats["final_rows"] == len(banks[row])
            assert expected_stats["planted_row_in_union"] == (tuple(key["T"][row]) in banks[row])
        reproduced.append(dict(union=count, whole_bank=pin(target), rows14_17=[len(banks[14]), len(banks[17])]))
    missing = [j for j, row in enumerate(key["T"]) if tuple(row) not in banks[j]]
    assert missing == [14, 17]
    checkpoint("STAGE0", status="PASS", missing=missing, retained=25, rows=27,
               messages_roundtripped=9, characters=1027, bit_exact_whole_banks=reproduced,
               reference=pin(reference_path), historical_input_pins=reference["inputs"],
               extra_input_pins=[pin(lm), pin(tool), pin(PR / "POOLS_EN_c.json")])


VARIANTS = {"types": 45, "bridge": 120}
ROW_EXTRA_CAP = 16384
BANK_MULTIPLIER = 3
PROBE_CAP = 1200


def saved_inputs(tag):
    if tag == "EN_a":
        return (ROOT / "generated/b2_1358/inputs/EN_a.json", RB / "inputs/DEV_EN_a.pool",
                RB / "banks/DEV_EN_a_d2_deg.bank")
    if tag == "FI0":
        old = ROOT / "generated/b2_1358"
        return old / "inputs/FI0.json", old / "inputs/FI0.pool", old / "banks/FI0_d2_deg.bank"
    if tag == "FI_b":
        return RB / "inputs/FI_b.json", BF / "inputs/FI_b.pool", BF / "banks/FI_b_d2_deg.bank"
    root = BP if tag == "EN_c" else RB
    return (root / "inputs" / f"{tag}.json", root / "inputs" / f"{tag}_union6.pool",
            root / "banks" / f"{tag}_d2_deg.bank")


def read_pools(pool, n, a):
    count, *values = map(int, pool.read_text().split())
    assert count == 6 and len(values) == count * n * a
    rows = list(zip(*([iter(values)] * n), strict=True))
    groups = [rows[index:index+a] for index in range(0, len(rows), a)]
    assert all(port.legal(dict(q=list(range(n)), T=list(map(list, group))), n, a) for group in groups)
    return list(zip(*groups, strict=True))


def matching_condition(packet, bank, tag, name, cap):
    # Isolate the prefix constraints and discard unknown ciphertext suffixes.
    sample = dict(packet)
    sample["crib"] = [[x for x in line if x is not None] for line in packet["crib"]]
    assert all(list(line) == original[:len(line)] for line, original in
               zip(sample["crib"], packet["crib"], strict=True))
    sample["ciphertext"] = [line[:len(known)] for line, known in
                            zip(packet["ciphertext"], sample["crib"], strict=True)]
    source = serialize(sample, tag, cap, bank)
    output = G / "outputs" / f"{tag}.json"
    port.timed([G / "condition", source, output, name], tag, cap + 30)
    stats = read(output)
    path = Path(str(output) + ".bank")
    if stats["status"] == "UNSAT":
        return [[] for _ in range(packet["a"])], stats, pin(path)
    assert stats["status"] in ("ROUND_DONE", "CAPPED")
    return port.bankread(path), stats, pin(path)


def priority(row, seeds):
    # Prefer agreements on moved cells. Identity agreements provide no evidence.
    return (-max(sum(v == seed[i] for i, v in enumerate(row) if v != i) for seed in seeds), row)


def budget_bank(frozen, candidates, seeds):
    ranked = [sorted(set(rows) - set(core), key=lambda row: priority(row, pool))
              for core, rows, pool in zip(frozen, candidates, seeds, strict=True)]
    allowances = [0] * len(ranked)
    remaining = (BANK_MULTIPLIER - 1) * sum(map(len, frozen))
    active = list(range(len(ranked)))
    # Deal one row per letter in ascending order, skipping exhausted queues.
    while remaining and active:
        next_active = []
        for j in active:
            limit = min(len(ranked[j]), ROW_EXTRA_CAP)
            if allowances[j] < limit and remaining:
                allowances[j] += 1
                remaining -= 1
                if allowances[j] < limit:
                    next_active.append(j)
        active = next_active
    augmented = [sorted(set(base).union(new[:count])) for base, new, count in
                 zip(frozen, ranked, allowances, strict=True)]
    assert all(set(base) <= set(new) for base, new in zip(frozen, augmented, strict=True))
    assert sum(map(len, augmented)) <= BANK_MULTIPLIER * sum(map(len, frozen))
    return augmented, ranked, allowances


def rebuild_case(tag, packet, pool, expected_bank=None, variants=tuple(VARIANTS)):
    start = port.awake()
    native = G / "inputs" / f"{tag}.in"
    native_input(packet, native)
    lm = G / f'lm_{packet["language"]}.bin'
    tool = BP / "banks_tool"
    base = G / "banks" / f"{tag}_frozen.bank"
    core = G / "banks" / f"{tag}_core.bank"
    for path, fallback in ((base, 1), (core, 0)):
        port.timed([tool, "build", native, lm, pool, path, 2, fallback,
                    path.with_suffix(".json"), "-"], path.stem, 180)
    if expected_bank is not None:
        assert base.read_bytes() == expected_bank.read_bytes(), tag
    frozen = port.bankread(base)
    seeds = read_pools(pool, packet["n"], packet["a"])
    result = {"case": tag, "frozen": dict(counts=list(map(len, frozen)), bank=pin(base),
              seconds=port.awake() - start), "variants": {}}
    for name in variants:
        began = port.awake()
        label = f"{tag}_{name}"
        relaxed = G / "banks" / f"{label}_relaxed.bank"
        counts = relaxed.with_suffix(".json")
        port.timed([G / "expand", native, lm, name, base, core, relaxed, counts], label + "_expand", 180)
        candidates, stats, filtered = matching_condition(packet, relaxed, label + "_filter", name, VARIANTS[name])
        final, ranked, allowances = budget_bank(frozen, candidates, seeds)
        bankpath = G / "banks" / f"{label}.bank"
        port.bankwrite(bankpath, final, packet["n"])
        # Save candidacy rank vectors for later grading, without passing a planted row to the builder.
        rankpath = G / "banks" / f"{label}_rank_order.bank"
        port.bankwrite(rankpath, ranked, packet["n"])
        result["variants"][name] = dict(
            bank=pin(bankpath), rank_order=pin(rankpath), counts=list(map(len, final)),
            provisional_counts=list(map(int, counts.read_text().split())),
            provisional_bank=pin(relaxed), filtered_bank=filtered,
            eligible_additions=list(map(len, ranked)), additions=allowances,
            condition=stats, seconds=port.awake() - began)
    return result


def retention(rows, truth):
    if truth is None:
        return None
    return [j for j, (group, row) in enumerate(zip(rows, truth["key"]["T"], strict=True))
            if tuple(row) not in group]


def grade_banks(result, packet, truth_entry):
    truth, spec = truth_entry if truth_entry is not None else (None, None)
    if truth:
        verify_key(packet, truth["key"], truth["plaintext"])
        result["planted_key_reference"] = spec
    for row in (result["frozen"], *result["variants"].values()):
        row["total"] = sum(row["counts"])
        missing = retention(port.bankread(check_pin(row["bank"])), truth)
        row["missing"] = missing
        row["retained"] = None if missing is None else packet["a"] - len(missing)
        if missing and "rank_order" in row:
            provisional = port.bankread(check_pin(row["provisional_bank"]))
            ranked = port.bankread(check_pin(row["rank_order"]))
            row["missing_diagnosis"] = {}
            for j in missing:
                target = tuple(truth["key"]["T"][j])
                if target in ranked[j]:
                    outcome = {"reason": "addition cap", "rank": ranked[j].index(target) + 1}
                elif target in provisional[j]:
                    outcome = {"reason": "supplementary prefix propagation or contradicted tentative catalogue"}
                else:
                    outcome = {"reason": "outside the supplementary catalogue"}
                row["missing_diagnosis"][j] = outcome
    return result


def stage1():
    checkpoint("STAGE1_BEGIN")
    assert read(R / "STAGE0.json")["status"] == "PASS"
    dependencies = [
        "b2_1358_banks.cpp", "rp1348_names.cpp", "tt1298_search.cpp", "fb1385_refill.cpp",
        "fb1385_support.h", "ng1381_run.py", "bp1400_run.py", "bp1400_build.py",
        "gd1404_guard.py", "mc1383_run.py", "fb1385_run.py", "tq1283_child.py",
        "ln1350_run.py", "rb1388_run.py", "lb1370_run.py", "tq1283_common.py"]
    checkpoint("DESIGN_FREEZE", status="FROZEN_BEFORE_RETENTION", variants={
        "types": "Start with frozen depth-two plus fallback. Supplement with all legal rows of absent depth-two cycle types and all legal rows when the pure depth-two row has fewer than 20 options. Intersect additions with forward/inverse crib and all-different closure.",
        "bridge": "Same supplementary catalogue plus legal third-conjugation neighbors of depth-two rows. After root closure, test singleton cells of sizes 2–8, smallest domain first, then greater crib action frequency, then native cell index. Delete only after a proved contradiction. Stop at the native cap."},
        fallback="Only add survivors under the relaxed catalogue. A contradiction in the tentative catalogue contributes no additions. Preserve every frozen row in the expanded bank.",
        caps_seconds=VARIANTS, row_extra_cap=ROW_EXTRA_CAP, max_case_expanded_growth=BANK_MULTIPLIER,
        drop_order="Rank each letter by maximum moved-cell agreements with any of the six saved seeds, descending, then lexicographic permutation. Allocate additions in rounds over ascending letter indices. Drop the lowest-ranked rows past the allocation or per-letter limit.",
        pick_order=["full retention on all six plants within growth limit", "minimum summed expanded rows across seven cases", "fewer parameters (types)"],
        fallback_pick="If neither reaches full retention, prefer EN_c 27/27, then more retained rows across plants, then the ordinary size and complexity rules. Decode only if EN_c reaches 27/27.",
        control_pick="Largest proportional expanded-bank growth among EN_a and FI0, ties to EN_a.",
        decode_plan="Frozen original and wider frequency beams, 1200 seconds each, paired. Frozen 1388 parity-probe preparation, 1200 worker-seconds per case. R0 selection then worst-message guard. Both searches must yield an endpoint; a watchdog cap cannot qualify the null as exhausted.",
        scripts=[pin(ROOT / "scripts" / name) for name in dependencies] +
                [pin(Path(__file__)), pin(ROOT / "scripts/bb1406_expand.cpp"), pin(ROOT / "scripts/bb1406_probe.cpp")],
        historical_receipts=[pin(PR / "PORTFOLIO_FREEZE.json"), pin(PR / "PINS.json"),
                             pin(GUARD / "SELECTION.json"), pin(GUARD / "GUARD_THRESHOLDS.json")])


def verify_design():
    design = read(R / "DESIGN_FREEZE.json")
    for spec in design["scripts"] + design["historical_receipts"]:
        check_pin(spec)
    import subprocess
    rendered = subprocess.check_output(["git", "show", "HEAD:results/bankbuild_1406_20261118/DESIGN_FREEZE.json"],
                                       cwd=ROOT, timeout=30)
    assert rendered == (R / "DESIGN_FREEZE.json").read_bytes()
    return design


def pin_case(tag):
    packet, pool, bank = saved_inputs(tag)
    references = []
    if tag in ("EN_a", "FI0"):
        references.append(read(B2 / "RUN_FREEZE.json")["banks"][tag]["two"])
        references.append(read(B2 / "STAGE0.json")["pools"][tag]["pool"])
        references.append(read(B2 / "STAGE0.json")["pools"][tag]["input"])
    elif tag == "FI_b":
        receipt = ROOT / "results/bankfinish_1396_20261118/BANK_FI_b.json"
        refs = read(receipt)
        references.append(refs["bank"])
        keys = [read(check_pin(row["key_output"]))["key"] for row in refs["components"]]
        assert list(map(int, pool.read_text().split())) == [
            6, *chain.from_iterable(chain.from_iterable(k["T"] for k in keys))]
        references.extend(row["key_output"] for row in refs["components"])
    else:
        receipt = (PR if tag == "EN_c" else port.RB) / f"BANK_{tag}.json"
        last = read(receipt)["pool_union_banks"][-1]
        references.extend([last["pool"], last["bank"]])
    for spec in references:
        check_pin(spec)
    if tag in ("EN_a", "FI0"):
        assert pin(pool)["sha256"] == references[1]["sha256"]
        assert read(packet) == read(check_pin(references[2]))
    return dict(packet=pin(packet), pool=pin(pool), bank=pin(bank), prior_checks=references)


def stage2():
    checkpoint("STAGE2_BEGIN")
    verify_design()
    assets = [RB / f"{stem}_{lang}.bin" for stem in ("lm", "S") for lang in ("en", "fi")]
    assets += [BP / "banks_tool", *port.BIN.values()]
    checkpoint("SAVED_INPUTS", cases={tag: pin_case(tag) for tag in TAGS},
               runtime=[pin(path) for path in assets])
    model_links()
    for src, out in (("bb1406_expand.cpp", "expand"), ("bb1406_probe.cpp", "condition")):
        port.timed(["clang++", "-std=c++17", "-O3", "-DNDEBUG", ROOT / "scripts" / src,
                    "-o", G / out], f"compile_{out}", 120)
    all_inputs = read(R / "SAVED_INPUTS.json")["cases"]
    built = []
    for tag in TAGS:
        info = all_inputs[tag]
        packet = read(check_pin(info["packet"]))
        assert set(packet) == {"n", "a", "readers", "language", "ciphertext", "crib"}
        assert sum(x is not None for line in packet["crib"] for x in line) == 385
        result = rebuild_case(tag, packet, check_pin(info["pool"]), check_pin(info["bank"]))
        checkpoint(f"BUILD_{tag}", **result)
        built.append((result, packet))
    checkpoint("RETENTION_INPUTS_SEALED", builds=[pin(R / f"BUILD_{tag}.json") for tag in TAGS])
    graded = [grade_banks(result, packet, known_key(result["case"], packet)) for result, packet in built]
    comparison = {}
    for name in VARIANTS:
        plants = [row["variants"][name] for row in graded if row["case"] != "gate_null"]
        comparison[name] = dict(full_retention=all(row["retained"] == 27 for row in plants),
                                EN_c_complete=plants[-1]["retained"] == 27,
                                retained=sum(row["retained"] for row in plants),
                                total_rows=sum(row["variants"][name]["total"] for row in graded))
    winner = min(VARIANTS, key=lambda name: (not comparison[name]["full_retention"],
                 not comparison[name]["EN_c_complete"], -comparison[name]["retained"],
                 comparison[name]["total_rows"], name != "types"))
    chosen = winner if comparison[winner]["EN_c_complete"] else None
    control = (max((row for row in graded if row["case"] in ("EN_a", "FI0")),
                   key=lambda row: row["variants"][winner]["total"] / row["frozen"]["total"])["case"]
               if chosen else None)
    checkpoint("STAGE2", cases=graded, comparison=comparison,
               selected=chosen, better=winner, control=control)


if __name__ == "__main__":
    globals()[sys.argv[1]]()
