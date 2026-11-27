"""Frontier-first synthetic W4 puzzle reader and stage controller."""

import json
import mmap
import subprocess
import sys
from math import prod
from pathlib import Path

from cd1917_intake import audit, matched, support
from cd1917_run import wire
from ff1926_intake import (
    BASE_ENGINE, JM, PF, ROOT, WORK, archived_inputs, answer_spec, awake, begin,
    checkpoint, differences, finish, folder, full_rows, load, oracle_policy, pin,
    rank_rows, read, receipt, run, setup, truncate, verify, write,
)
from pf1924_pilot import backbone, D_LADDER

SOURCE = ROOT / "scripts/ff1926_frontier.cpp"
ENGINE = WORK / "ff1926_frontier"
CASES = ("EN1-600", "FA-480", "FB-480", "FA-360", "shuffle-480", "EN-shuffle-600")
MENU_CPU = 300
BACKBONE_CPU = 300
MAIN_CPU = 1500
READ_MIN = 1007


def build(end):
    run(["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror",
         SOURCE, "-o", ENGINE], end)


def native(mode, packet, q, policy, label, cap, end):
    work = folder(label)
    data, decision, keys, sets = (work / f"ff1926_{name}" for name in
                                 ("frontier.txt", f"{mode}.json", "frontier.jsonl", "set_row"))
    wire(data, packet, q, policy)
    target = sets if mode == "profile" else keys
    run([ENGINE, mode, data, decision, target, str(cap), str(end)], end + 2)
    result = read(decision)
    result["wire"] = pin(data)
    if mode == "profile":
        for row in result["rows"]:
            if not row["implicit_all"]:
                row["set"] = pin(Path(f"{sets}{row['row']}.bin"))
                assert row["set"]["bytes"] == 8 * row["count"]
        return result, []
    witnesses = [json.loads(line) for line in keys.read_text().splitlines()]
    assert len(witnesses) == result["keys"]
    if witnesses:
        result["witnesses"] = pin(keys)
    return result, witnesses


def compact_move(row):
    cells = support(row)
    padding = [255] * (4 - len(cells))
    return bytes(cells + padding + [row[p] for p in cells] + padding)


def member(record, row):
    if record["implicit_all"]:
        return sorted(row) == list(range(len(row))) and len(support(row)) <= 4
    path = ROOT / record["set"]["path"]
    if not path.stat().st_size:
        return False
    target = compact_move(row)
    with path.open("rb") as stream, mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as data:
        index = data.find(target)
        while index >= 0:
            if index % len(target) == 0:
                return True
            index = data.find(target, index + 1)
    return False


def modes(packet, fixed, clamps=None):
    clamps = clamps or {}
    return [(1, fixed[x]) if x in fixed else (0, clamps[x]) if x in clamps else (-1, [])
            for x in range(packet["a"])]


def search(packet, q, policy, label, cap, end, rest=None):
    if cap <= 0:
        return dict(status="CAPPED", cpu_seconds=0), None
    # Leave a slice of the same budget for the unchanged reader's handoff.
    candidate, keys = native("first", packet, q, policy, label, 0.97 * cap, end)
    main_cpu = candidate["solver_cpu_seconds"]
    result = dict(status=candidate["status"], cpu_seconds=main_cpu, frontier_search=candidate)
    if not keys:
        return result, None
    chosen = keys[0]
    result["frontier_replay"] = audit(packet, chosen)
    decision = rest if rest is not None else policy
    handed = [(0, support(chosen["T"][x])) if mode == -1 else (mode, value)
              for x, (mode, value) in enumerate(decision)]
    launched, keys = finish(packet, q, handed, f"{label}_cd1917", cap - main_cpu, end)
    result.update(status=launched["status"], cd1917=launched,
                  cpu_seconds=main_cpu + launched["solver_cpu_seconds"])
    if not keys:
        return result, None
    result["replay"] = audit(packet, keys[0])
    return result, keys[0]


def grade(packet, witness, truth):
    replay = audit(packet, witness)
    residual = differences(witness, truth)
    return dict(read=replay["letters"] - len(residual) >= READ_MIN, messages=replay["messages"],
                letters=replay["letters"], correct_letters=replay["letters"] - len(residual),
                replay_equivalent_differences=residual, replay=replay,
                starting_slots_correct=sum(x == y for x, y in zip(witness["q"], truth["q"], strict=True)),
                exact_moves=sum(x == y for x, y in zip(witness["T"], truth["T"], strict=True)))


def sparse_key(witness):
    return dict(starting_deck=witness["q"],
                moves=[[[p, row[p]] for p in support(row)] for row in witness["T"]])


def stage1():
    assert read(receipt("STAGE0"))["status"] == "PASS"
    end = begin(1)
    build(end)
    packet = load(archived_inputs("EN1-600")[0])
    core = read(PF / "pf1924_EN1-600_d4_BACKBONE.json")
    reset = [glyph for _, glyph in core["recovered_starting_slots"]]
    fixed = full_rows(packet["n"], core["recovered_moves"])
    frozen = dict(source=pin(SOURCE), binary=pin(ENGINE), recovered_backbone=pin(
        PF / "pf1924_EN1-600_d4_BACKBONE.json"), lookahead_ticks=128, unknown_read_cap=96,
        oracle_search_cpu=120, gate_product_limit=10 ** 6, min_correct=READ_MIN,
        new_order="Choose the currently anchored row with the fewest surviving exact moves; ties use row index.",
        policy="Infer an unknown read from its candidate-specific exact deck. Stop at a different unbound row "
               "after checking that row's read. Refresh anchors after each branch. Full replay certifies a leaf.")
    checkpoint("STAGE1_RULE", status="FROZEN", **frozen)
    profile, _ = native("profile", packet, reset, modes(packet, fixed), "pilot_backbone", 180, end)
    assert profile["status"] == "COMPLETE", profile
    checkpoint("STAGE1_PROFILE", status="SEALED", profile=profile)
    truth = load(answer_spec("EN1-600"))
    rows = profile["rows"]
    for row in rows:
        row["true_move_survives"] = member(row, truth["T"][row["row"]])
    product = prod(row["count"] for row in rows)
    if not all(row["true_move_survives"] for row in rows):
        checkpoint("STAGE1", status="SOUNDNESS_FAILURE", profile=profile, product=product)
        return
    dropped = load(core["source"])["dropped"]
    other = set(range(packet["a"])) - set(dropped) - set(fixed)
    clamps = {x: support(truth["T"][x]) for x in other}
    oracle, witness = search(packet, truth["q"], modes(packet, fixed, clamps),
                             "ordered_oracle", 120, end, oracle_policy(truth, dropped))
    if witness:
        oracle["grade"] = grade(packet, witness, truth)
        oracle["replay_key"] = sparse_key(witness)
    status = "PASS" if oracle.get("grade", {}).get("read") or product <= 10 ** 6 else "GATE_CLOSED"
    checkpoint("STAGE1", status=status, profile=profile, product=product, oracle=oracle,
               oracle_scope="True reset and supports on every retained row. The 22 recovered exact moves guide "
                            "frontier order; cd1917 receives only the supports after the new free supports bind.",
               anchored_product=prod(row["count"] for row in rows if row["anchors"]))


def prefix_once(packet, domains, label, d, dropped, cap, end):
    prefix, reduced, active, lengths = truncate(packet, domains, dropped)
    work = folder(f"{label}_d{d}")
    data, menu, decision = (work / f"ff1926_prefix_{x}.json" for x in ("packet", "menu", "decision"))
    write(data, prefix)
    write(menu, reduced)
    run([sys.executable, "-B", ROOT / "scripts/jm1896_solver.py", data, menu, decision,
         str(end), str(cap)], end + 2)
    outcome = read(decision)
    summary = dict(d=d, dropped=dropped, prefix_lengths=lengths, lengths_sum=sum(lengths),
                   menu_cpu_seconds=outcome["solver_cpu_seconds"], menu_status=outcome["status"],
                   menu_reason=outcome.get("reason"), sat_calls=outcome.get("sat_calls"),
                   width=outcome.get("rank_width"), prefix_packet=pin(data), prefix_menu=pin(menu),
                   menu_decision=pin(decision))
    return summary, prefix, reduced, active, outcome.get("key")


def decode_case(packet, domains, label, cap, end):
    order, _ = rank_rows(packet)
    used = 0.0
    rungs = []
    result = dict(rungs=rungs)
    for d in D_LADDER:
        if used >= cap or awake() >= end:
            break
        dropped = order[:d]
        rung, prefix, reduced, active, witness = prefix_once(
            packet, domains, label, d, dropped, min(MENU_CPU, cap - used), end)
        rung["active_rows"] = active
        rungs.append(rung)
        used += rung["menu_cpu_seconds"]
        if witness is None:
            continue
        prefix_replay = audit(prefix, witness)
        result.update(d=d, prefix_replay=prefix_replay)
        core = backbone(prefix, reduced, witness, min(BACKBONE_CPU, cap - used), end)
        used += core["cpu_seconds"]
        fixed = {active[x]: witness["T"][x] for x in core["rows"]}
        result["backbone"] = dict(core, rows=sorted(fixed), supports=[active[x] for x in core["supports"]],
                                  reset_slots_fixed=len(core["slots"]), moves_fixed=len(fixed))
        if used >= cap or awake() >= end:
            return result | dict(status="CAPPED", solver_cpu_seconds=used), None
        q = witness["q"]
        result["reset_scope"] = (
            "all prefix-menu slots certified" if len(core["slots"]) == packet["n"]
            else "a representative reset from the exact prefix witness; unresolved slots are conditional")
        # A full-length prefix witness already covers all ciphertext. Assigning
        # identity to its unused letters completes the legal key without a search.
        if sum(map(len, packet["ciphertext"])) == prefix_replay["letters"]:
            full = dict(q=q, T=[list(range(packet["n"])) for _ in range(packet["a"])],
                        plaintext=[[active[x] for x in body] for body in witness["plaintext"]])
            for x, row in zip(active, witness["T"], strict=True):
                full["T"][x] = row
            audit(packet, full)
            profile, _ = native("profile", packet, q, modes(packet, fixed), f"{label}_sets",
                                min(180, 0.5 * (cap - used)), end)
            used += profile["cpu_seconds"]
            checked, keys = finish(packet, q, [(0, support(row)) for row in full["T"]],
                                   f"{label}_full_prefix_cd1917", cap - used, end)
            used += checked["solver_cpu_seconds"]
            result.update(cd1917=checked, profile=profile, full_prefix_replay=True)
            chosen = keys[0] if keys else full
            result["replay"] = audit(packet, chosen)
            return result | dict(status="KEY", solver_cpu_seconds=used), chosen
        profile, _ = native("profile", packet, q, modes(packet, fixed), f"{label}_sets",
                            min(180, 0.5 * (cap - used)), end)
        used += profile["cpu_seconds"]
        result["profile"] = profile
        if profile["status"] == "START_CONFLICT":
            return result | dict(status="KEYLESS_AT_FRONTIER", solver_cpu_seconds=used), None
        if profile["status"] == "COMPLETE" and any(row["count"] == 0 for row in profile["rows"]):
            return result | dict(status="KEYLESS_AT_FRONTIER", solver_cpu_seconds=used), None
        decision, complete = search(packet, q, modes(packet, fixed), label, cap - used, end)
        used += decision["cpu_seconds"]
        result["finish"] = decision
        status = "KEYLESS_AT_FRONTIER" if decision["status"] == "KEYLESS" else decision["status"]
        return result | dict(status=status, solver_cpu_seconds=used), complete
    limited = awake() >= end or used >= cap or any(r["menu_status"] == "CAPPED" for r in rungs)
    return result | dict(status="CAPPED" if limited else "KEYLESS_PREFIX_LADDER",
                         solver_cpu_seconds=used), None


def glyph_shuffle():
    from unittest.mock import patch

    import cp1876_pilot as ties
    import cr1413_prepare
    import ctw1873_practice as geometry
    import fl1887_intake as ladder

    archive = read(JM / "jm1896_INTAKE.json")
    detector = archive["detector"]
    en = archive["decks"]["EN1"]
    packet = load(archived_inputs("EN1-600")[0])
    seed = ladder.seed("EN1", "shuffle")
    with patch.object(geometry, "DETECTOR", ROOT / verify(detector)["path"]), patch.object(
            cr1413_prepare, "matched_null", ladder.shuffle_with_fixed_messages):
        control, evidence = ties.shuffle(packet, load(en["windows"]), seed)
    assert matched(packet, control) == evidence["changed"]
    path = folder("EN_shuffle_input") / "ff1926_EN_shuffle.packet.json"
    write(path, control)
    _, menu = archived_inputs("EN1-600")
    return dict(packet=pin(path), menu=menu, detector=detector, windows=en["windows"],
                initial_seed=seed, audit=evidence, algorithm="1887 fixed-message 1876 window-preserving shuffle")


def case(tag, packet_spec, menu_spec, label, end):
    checkpoint(label + "_START", status="RUNNING", tag=tag, budget_cpu_seconds=MAIN_CPU,
               packet=packet_spec, menu=menu_spec)
    packet, domains = load(packet_spec), load(menu_spec)
    result, witness = decode_case(packet, domains, label, MAIN_CPU, end)
    if witness:
        path = folder(label) / "ff1926_witness.json"
        write(path, witness)
        result["witness"] = pin(path)
        result["replay_key"] = sparse_key(witness)
    checkpoint(label + "_SEALED", status=result["status"], tag=tag, result=result)
    if witness and not tag.startswith(("shuffle", "EN-shuffle")):
        answer = answer_spec(tag)
        if tag.startswith(("FA", "FB")):
            receipts = ROOT / "results/resetfirst_1913_20261127/rf1913_STAGE0.json"
            reference = "FB-360" if tag.startswith("FB") else tag
            expected = read(receipts)["inputs"][reference]["truth"]
            assert (answer["bytes"], answer["sha256"]) == (expected["bytes"], expected["sha256"])
        result["grade"] = grade(packet, witness, load(answer))
        result["grade"]["answer_pin"] = answer
    if tag.startswith(("shuffle", "EN-shuffle")):
        result["control_has_legal_plaintext"] = bool(witness)
    checkpoint(label, status=result["status"], tag=tag, result=result)
    return result


def stage2():
    from ff1926_toys import checks

    assert read(receipt("STAGE1"))["status"] == "PASS"
    end = begin(2)
    build(end)
    check = checks(end)
    checkpoint("STAGE2_TOYS", status="PASS", **check)
    no_loss = {}
    for tag in ("FA-480", "FB-480"):
        outcome = case(tag, *archived_inputs(tag), f"CHECK_{tag}", end)
        no_loss[tag] = outcome.get("grade", {}).get("read", False)
    status = "PASS" if all(no_loss.values()) else "GATE_CLOSED"
    checkpoint("STAGE2", status=status, no_loss=no_loss, toy_checks=pin(receipt("STAGE2_TOYS")))
    if status != "PASS":
        return
    control = glyph_shuffle()
    checkpoint("EN_CONTROL", status="PREPARED", **control)
    specs = {tag: dict(zip(("packet", "menu"), archived_inputs(tag), strict=True))
             for tag in CASES if tag != "EN-shuffle-600"}
    specs["EN-shuffle-600"] = {field: control[field] for field in ("packet", "menu")}
    files = ("ff1926_frontier.cpp", "ff1926_run.py", "ff1926_intake.py", "ff1926_toys.py",
             "pf1924_pilot.py", "jm1896_solver.py", "cd1917_search.cpp", "cd1917_run.py",
             "cd1917_intake.py")
    checkpoint("FREEZE", status="FROZEN", version="ff1926-v1", code=[pin(ROOT / "scripts" / f) for f in files],
               binaries=[pin(ENGINE), pin(BASE_ENGINE)], cases=specs, order=CASES,
               cpu_budget_case=MAIN_CPU, rank_ladder=D_LADDER, menu_cpu_limit=MENU_CPU,
               backbone_cpu_limit=BACKBONE_CPU, profile_cpu_limit=180, min_correct=READ_MIN,
               toy_checks=pin(receipt("STAGE2_TOYS")), pilot=pin(receipt("STAGE1")), workers=1,
               selected_output="First exact prefix in the ladder, then first ordered exact witness. "
                               "Certify full replay before grading. The control menus equal the corresponding plants.",
               owner_gate_credit=False)


def stage3():
    end = begin(3)
    freeze = read(receipt("FREEZE"))
    push = read(receipt("FREEZE_PUSHED"))
    assert freeze["status"] == "FROZEN" and push["status"] == "PUSHED"
    assert push["freeze"] == pin(receipt("FREEZE"))
    for spec in (*freeze["code"], *freeze["binaries"]):
        verify(spec)
    outcomes = {}
    for tag in CASES:
        label = f"FROZEN_{tag}"
        prior = read(receipt(label))
        if prior:
            outcomes[tag] = prior["result"]
            continue
        if awake() >= end:
            break
        outcomes[tag] = case(tag, **{f"{name}_spec": spec for name, spec in freeze["cases"][tag].items()},
                             label=label, end=end)
    checkpoint("STAGE3", status="COMPLETE" if len(outcomes) == len(CASES) else "AWAKE_LIMIT",
               cases={tag: dict(status=v["status"], d=v.get("d"), grade=v.get("grade"),
                                solver_cpu_seconds=v["solver_cpu_seconds"], receipt=pin(receipt(f"FROZEN_{tag}")))
                      for tag, v in outcomes.items()})


if __name__ == "__main__":
    setup()
    stage = int(sys.argv[1])
    try:
        {1: stage1, 2: stage2, 3: stage3}[stage]()
    except Exception as exc:
        checkpoint(f"STAGE{stage}_ERROR", status="INCOMPLETE", failure=f"{type(exc).__name__}: {exc}")
        raise
