"""Run the frozen English W4 practice reader with local, independently graded packets."""

from collections import deque
from hashlib import sha256
import os
from pathlib import Path
from random import SystemRandom
import shutil
import signal
import subprocess
import sys
from time import sleep
from unittest.mock import patch

import cp1876_pilot as ties
import cr1413_prepare
import ctw1873_practice as geometry
import ff1926_intake as intake
import ff1926_run as reader
import fl1887_intake as ladder
import jm1896_run as joint
import lw1780_data
import sj1902_run as seal
from cd1917_intake import audit, matched
from el1774_model import Practice
from fr1930_run import expand
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from nj1775_model import bank
from pf1924_pilot import prefix_census
from rc1879_moves import row_grades
from se1731_panel import checked, confirm_pushed, git
from se1935_sources import LABELS, OUT, WORK
from sj1902_watchdog import sampled_cpu
from wr1784_rule import bans, row_legal
from wr1784_runtime import push

SCRIPT = Path(__file__).resolve()
PREVIOUS = ROOT / "results/frontiers_1930_20261127"
DECLARATION = PREVIOUS / "FREEZE.json"
MENU_DECLARATION = joint.OUT / "jm1896_FREEZE.json"
DETECTOR_SPEC = read(ties.PREVIOUS / "ctw1873_STAGE0.json")["detector"]
ENGINE_SPEC = read(DECLARATION)["native"]
VAULT = WORK / "evaluator/sealed.json"
CASE_CPU = 1500
MENU_CPU = 1100
ROOT_CPU = 100
REHEARSAL = ("R1", "EN0-600", "R2", "R1-shuffle", "R3")
PANEL = tuple(case for tag in LABELS[3:] for case in (tag, f"{tag}-shuffle"))
READ_MIN = 1007
CLOSEOUT_AWAKE = 300


def receipt(label):
    return OUT / f"{label}.json"


def load(label):
    return read(receipt(label))


def checkpoint(label, status, **fields):
    entry = dict(utc=utc(), awake_seconds=round(awake() - load("START")["awake_origin"], 3),
                 status=status, **fields)
    write(receipt(label), entry)
    print(label, status, entry["awake_seconds"], flush=True)
    return entry


def begin(stage, budget=None):
    label = f"{stage}_START"
    info = load(label)
    if info:
        end = info["awake_deadline"]
    else:
        origin = load("START")["awake_origin"]
        end = origin + 14400 - (60 if stage == "STAGE3" else CLOSEOUT_AWAKE)
        if budget is not None:
            end = min(end, (origin if stage == "STAGE0" else awake()) + budget)
        checkpoint(label, "RUNNING", awake_deadline=end, stage_cap_seconds=budget,
                   free_disk_bytes=free_disk())
    sufficient_time(end)
    return end


def sufficient_time(end):
    if awake() >= end:
        raise TimeoutError("Stage reached its measured awake deadline")


def prepare_frozen():
    end = begin("STAGE0", 1500)
    assert load("REPLAY")["replay"]["messages"] == 9
    freeze = read(DECLARATION)
    assert freeze["version"] == "ff1930-v2"
    for spec in [*freeze["code"], freeze["native"], freeze["inherited_binary"]]:
        verify(spec)
    assert git("show", f"7bd0ba818:{DECLARATION.relative_to(ROOT)}").stdout == DECLARATION.read_bytes()
    archived = PREVIOUS / "FROZEN_EN1-600.json"
    assert git("show", f"79cd4b3b8:{archived.relative_to(ROOT)}").stdout == archived.read_bytes()
    key = read(archived)["result"]["replay_key"]
    packet = read(checked(freeze["cases"]["EN1-600"]["packet"]))
    witness = expand(key, packet)
    assert witness == read(checked(read(archived)["result"]["witness"]))
    assert audit(packet, witness)["letters"] == 1027

    old = read(MENU_DECLARATION)
    from pysat import __version__
    assert old["solver"]["pysat_version"] == __version__
    (WORK / "assets").mkdir(exist_ok=True)
    assets = {}
    for name, original in old["assets"].items():
        target = WORK / "assets" / name
        if not target.exists():
            shutil.copy2(checked(original), target)
        assets[name] = verify(original, target)
    sources = read(ties.PREVIOUS / "ctw1873_SOURCES.json")["books"]
    controls = {}
    for tag in ("en0", "en1"):
        raw, truth = ties.replay_1873(tag)
        cuts = geometry.random_prefixes(list(map(len, raw["crib"])), 600, geometry.seed(tag, "supply"))
        assert cuts == ties.cuts(raw["crib"])
        tied, mask, windows, details = supply(raw, truth, cuts)
        assert tied == read(checked(ties.input_pin(tag, "tied")))
        if tag == "en1":
            assert tied == packet
        controls[tag] = dict(book=sources[tag]["id"], generator_receipt=pin(
            ties.PREVIOUS / "ctw1873_STAGE1.json"), cuts=cuts, packet=ties.input_pin(tag, "tied"),
            replay=audit(tied, truth), supply=details)
        if tag == "en0":
            save_input("EN0-600", tied, mask, details)
            store_answer("EN0-600", dict(key=truth, windows=windows))
    checkpoint("GENERATOR", "REPRODUCED", archived_controls=controls,
               framing=pin(geometry.FRAME), trim=pin(geometry.TRIM), detector=verify(DETECTOR_SPEC),
               generator=code_pins("ctw1873_practice.py", "lw1780_data.py", "el1774_model.py",
                                   "nj1775_model.py", "cp1876_pilot.py", "fl1887_intake.py"),
               proposer=pin(MENU_DECLARATION), proposer_assets=assets,
               pysat_version=__version__)
    sufficient_time(end)


def code_pins(*names):
    return [pin(ROOT / "scripts" / name) for name in names]


def supply(raw, truth, cuts):
    with patch.object(geometry, "DETECTOR", checked(DETECTOR_SPEC)):
        maximal, trimmed = geometry.detect(raw["ciphertext"])
    tied, added, contested, conflicts = geometry.copy_letters(raw["crib"], trimmed)
    codes = [[1 if known is not None else int(copy is not None) * 2
              for known, copy in zip(before, after, strict=True)]
             for before, after in zip(raw["crib"], tied, strict=True)]
    wrong = [[m, t] for m, t, x in added if truth["plaintext"][m][t] != x]
    return (raw | {"crib": tied}, dict(cuts=cuts, mask=codes), dict(maximal=maximal, trimmed=trimmed),
            dict(original=sum(cuts), copied=len(added), effective=sum(cuts) + len(added),
                 wrong_copy_cells=wrong, contested=len(contested), originally_conflicting=len(conflicts)))


def answer_path(tag):
    return WORK / "evaluator" / f"{tag}.json"


def store_answer(tag, value):
    answer_path(tag).parent.mkdir(mode=0o700, exist_ok=True)
    write(answer_path(tag), value)


def save_input(tag, packet, mask, details, **fields):
    directory = WORK / "packets"
    directory.mkdir(exist_ok=True)
    specs = {}
    for kind, item in (("packet", packet), ("mask", mask)):
        path = directory / f"{tag}.{kind}.json"
        write(path, item)
        specs[kind] = pin(path)
    return specs | dict(supply=details, **fields)


def draw(tag, book, seeds, shuffle):
    deck_seed, supply_seed, shuffle_seed = seeds
    model = Practice(read(geometry.FRAME)["framing"], {book["id"]: ties.book_body(book)})
    cuts = geometry.random_prefixes(model.lengths, 600, supply_seed)
    with patch.object(lw1780_data, "bank", lambda _, seed: bank("floor", seed)):
        raw, truth, evidence = lw1780_data.draw(model, book, deck_seed, cuts)
    assert not evidence["stats"]["doubles"] and raw["sites"] == list(bank("floor", deck_seed))
    assert audit(raw, truth)["letters"] == 1027
    packet, mask, windows, details = supply(raw, truth, cuts)
    answer = dict(key=truth, windows=windows, seeds=seeds, book=book["id"], draw=evidence,
                  untied_crib=raw["crib"], copy_diagnostics=details)
    public_supply = {k: details[k] for k in ("original", "copied", "effective")}
    packets = {tag: save_input(tag, packet, mask, public_supply)}
    if shuffle:
        with (patch.object(geometry, "DETECTOR", checked(DETECTOR_SPEC)),
              patch.object(cr1413_prepare, "matched_null", ladder.shuffle_with_fixed_messages)):
            shuffled, control = ties.shuffle(packet, windows, shuffle_seed)
        assert matched(packet, shuffled) == control["changed"]
        answer["shuffle_audit"] = control
        packets[f"{tag}-shuffle"] = save_input(f"{tag}-shuffle", shuffled, mask, public_supply,
                                              matched=tag, changed=control["changed"])
    return packets, answer


def prepare_rehearsal():
    end = begin("STAGE1", 4800)
    assert load("STAGE0")["status"] == "PASS"
    books = load("SOURCES")["selected"]
    historic = load("GENERATOR")["archived_controls"]["en0"]
    packets = {"EN0-600": {
        kind: pin(WORK / "packets" / f"EN0-600.{kind}.json") for kind in ("packet", "mask")
    } | {"supply": historic["supply"]}}
    for tag in LABELS[:3]:
        sufficient_time(end)
        seeds = [geometry.seed(f"step1935-{tag}", label) for label in ("deck", "supply", "shuffle")]
        inputs, answer = draw(tag, books[tag], seeds, tag == "R1")
        packets.update(inputs)
        store_answer(tag, answer)
    checkpoint("REHEARSAL_INPUTS", "OPENED", packets=packets,  solver_cpu_per_case=CASE_CPU,
               schedule=REHEARSAL, read_minimum=READ_MIN,
               rehearsal_rule="At least two of R1–R3 read, with R1-shuffle keyless.")


def configure_proposer(end):
    seal.WORK = WORK
    seal.OUT = OUT
    seal.SCRIPT = SCRIPT
    seal.RESERVE = 0
    seal.PROPOSAL_CPU = MENU_CPU
    seal.intake.remaining = lambda: end - awake()
    seal.configure()
    runner = joint.prior.runner
    stock_collect = runner.collect_parallel
    runner.collect_parallel = lambda tags, launch, accept: stock_collect(tags, launch, accept, workers=1)
    # Correct the units of live CPU samples on this Mac without changing the proposal schedule.
    for module in (joint.prior.paired, joint.prior.runtime):
        module.task_info = sampled_cpu


def en0_menu():
    archive = read(ties.receipt("STAGE1_PROPOSALS"))
    state = read(checked(archive["proposal_state"]))["cp1876_en0-tied"]
    starts = [state[str(index)] for index in joint.prior.runner.STARTS]
    for start in starts:
        checked(start["proposal"])
    selected = joint.prior.runner.choose(starts)
    assert selected == archive["cases"]["en0-tied"]["selection"]
    return dict(status="COMPLETE", cpu_seconds=0, rows=starts, selection=selected, completed=len(starts))


def propose(tag, spec, packet, end):
    saved = load(f"MENU_{tag}")
    if saved is not None:
        if saved.get("arm"):
            checked(saved["arm"])
        return saved
    configure_proposer(end)
    name = f"se1935_{tag}"
    initial = load(f"PREP_CAP_{tag}")
    entry = None
    if tag == "EN0-600":
        menu = en0_menu()
    else:
        if initial:
            entry = initial["root"]
            for part in ("packet", "domains", "prefix", "evidence"):
                verify(entry[part])
        else:
            entry = joint.prior.prepare(name, spec)
        menu = joint.prior.paired.proposals({name: entry}, name)[name]
    arm = None
    if menu["status"] == "COMPLETE":
        mask = read(checked(spec["mask"]))["mask"]
        choices = joint.domains(name, packet, mask, menu)
        arm = choices["arms"]["A"]["input"]
    else:
        choices = None
    proposal_cpu = menu["cpu_seconds"] + (initial["proposal_cpu_seconds"] if initial else 0)
    return checkpoint(f"MENU_{tag}", menu["status"], arm=arm, root=entry, choices=choices,
                      starts_completed=menu["completed"], proposal_cpu_seconds=proposal_cpu,
                      resumed_preparation=pin(receipt(f"PREP_CAP_{tag}")) if initial else None,
                      source="Archived 1876 EN0 proposals" if tag == "EN0-600" else "Independent 19-start run",
                      selected_index=menu["selection"]["index"] if menu["selection"] else None,
                      proposals=[{k: row[k] for k in ("index", "hits", "loss", "proposal", "timing")}
                                 for row in menu["rows"]],
                      interruption=menu.get("interruption"))


def folder(label):
    directory = WORK / "solver" / label
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def parts(result):
    finish = result.get("finish", {})
    profile = result.get("profile", {}).get("cpu_seconds", 0)
    search = finish.get("frontier_search", {}).get("solver_cpu_seconds", 0)
    return dict(menu=sum(row["menu_cpu_seconds"] for row in result["rungs"]),
                backbone=result.get("backbone", {}).get("cpu_seconds", 0),
                frontier=profile + search, frontier_profile=profile, frontier_search=search,
                finish=finish.get("cd1917", result.get("cd1917", {})).get("solver_cpu_seconds", 0))


def failure_stage(result, key):
    if key:
        return "complete replay"
    if not result.get("d"):
        return "prefix menus"
    if not result.get("profile"):
        return "backbone"
    if not result.get("finish", {}).get("cd1917"):
        return "frontier"
    return "finish"


def validate(packet, key):
    known_bans = bans(packet["crib"], packet["ciphertext"], packet["a"])
    assert all(row_legal(row, x, packet["sites"], packet["n"], known_bans[x])
               for x, row in enumerate(key["T"]))
    replay = audit(packet, key)
    assert replay["messages"] == 9 and replay["letters"] == 1027
    return replay


def run_case(tag, end, sealed):
    sufficient_time(end)
    free_disk()
    if sealed:
        assert VAULT.stat().st_mode & 0o777 == 0
    inputs = load("PROTOCOL" if sealed else "REHEARSAL_INPUTS")["packets"]
    spec = inputs[tag]
    packet = read(checked(spec["packet"]))
    started = awake()
    menu = propose(tag, spec, packet, end)
    result, key = dict(status="PROPOSER_INCOMPLETE", rungs=[], solver_cpu_seconds=0), None
    if menu["arm"] is not None:
        sufficient_time(end)
        with (patch.multiple(reader, folder=folder, ENGINE=checked(ENGINE_SPEC)),
              patch.object(intake, "folder", folder)):
            result, key = reader.decode_case(packet, read(checked(menu["arm"])), tag, CASE_CPU, end)
    witness = replay = None
    if key:
        replay = validate(packet, key)
        path = WORK / "witnesses" / f"{tag}.json"
        path.parent.mkdir(exist_ok=True)
        write(path, key)
        witness = pin(path)
    result_status = result["status"]
    case_cpu = result["solver_cpu_seconds"]
    keyless = not key and result_status == "KEYLESS_PREFIX_LADDER"
    checkpoint(f"DECISION_{tag}", result_status, case=tag, packet=spec["packet"], supply=spec["supply"],
               solver=result, witness=witness, replay=replay, keyless=keyless,
               terminal_stage=failure_stage(result, key) if menu["arm"] else "proposer",
               solver_cpu_seconds=case_cpu, solver_within_budget=case_cpu <= CASE_CPU,
               cpu_by_part=parts(result), menu=pin(receipt(f"MENU_{tag}")),
               root_cpu_seconds=menu["root"]["root_timing"]["cpu_seconds"] if menu["root"] else 0,
               proposal_cpu_seconds=menu["proposal_cpu_seconds"], elapsed_awake=round(awake()-started, 3))


def run_group(cases, end, sealed):
    queue = deque(case for case in cases if not receipt(f"DECISION_{case}").exists())
    active = {}
    errors = {}
    logs = WORK / "case_logs"
    logs.mkdir(exist_ok=True)
    try:
        while (queue or active) and awake() < end:
            while queue and len(active) < 2:
                tag = queue.popleft()
                with (logs / f"{tag}.log").open("ab") as stream:
                    active[tag] = subprocess.Popen(
                        [sys.executable, "-B", SCRIPT, "case", tag, str(end), str(int(sealed))],
                        stdout=stream, stderr=subprocess.STDOUT, start_new_session=True)
            for tag, process in list(active.items()):
                returncode = process.poll()
                if returncode is None:
                    continue
                del active[tag]
                if returncode:
                    errors[tag] = (logs / f"{tag}.log").read_text()[-2200:]
                    print(tag, errors[tag], flush=True)
            if active:
                sleep(2)
    finally:
        for tag, process in active.items():
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGTERM)
            process.wait(timeout=10)
            errors[tag] = "Measured awake deadline"
    return errors | dict.fromkeys(queue, "Measured awake deadline before launch")


def grade(tag, answer):
    decision = load(f"DECISION_{tag}")
    if decision is None:
        return None
    raw = decision["solver"]
    packet = read(checked(decision["packet"]))
    truth = answer["key"]
    reference = packet | {"crib": answer.get("untied_crib", packet["crib"])}
    assert audit(reference, truth)["letters"] == 1027
    menu = load(f"MENU_{tag}")
    arm = read(checked(menu["arm"])) if menu["arm"] else None
    diagnostic_packet = packet
    if answer.get("copy_diagnostics", {}).get("wrong_copy_cells"):
        consistent_crib = [[x if x == planted else None for x, planted in zip(row, text, strict=True)]
                           for row, text in zip(packet["crib"], truth["plaintext"], strict=True)]
        diagnostic_packet = packet | {"crib": consistent_crib}
    prefix_checks = []
    for rung in raw["rungs"]:
        census = prefix_census(diagnostic_packet, truth, rung["dropped"], rung["prefix_lengths"])
        missing = [x for x in census["rows_applied_before_last_read"]
                   if x not in rung["dropped"] and truth["T"][x] not in arm[x]]
        prefix_checks.append(dict(d=rung["d"], dropped=rung["dropped"],
                                  lengths=rung["prefix_lengths"], menu_status=rung["menu_status"],
                                  hidden_dropped=census["hidden_dropped"],
                                  excludes_planted_letters=not census["planted_prefix_admitted"],
                                  planted_moves_missing_on_used_rows=missing))
    recovered = None
    if decision["witness"]:
        key = read(checked(decision["witness"]))
        replay = validate(packet, key)
        residuals = [[m, t, planted, readback]
                     for m, (actual, candidate) in enumerate(zip(truth["plaintext"], key["plaintext"], strict=True))
                     for t, (planted, readback) in enumerate(zip(actual, candidate, strict=True))
                     if planted != readback]
        correct = replay["letters"] - len(residuals)
        recovered = dict(correct_letters=correct, exact_reencryption=replay["forward"], messages=9,
                         residuals_replay_equivalent=residuals,
                         text_sha256=sha256(bytes(x for body in key["plaintext"] for x in body)).hexdigest())
    backbone = None
    if raw.get("d"):
        rung = next(row for row in raw["rungs"] if row["d"] == raw["d"])
        prefix_key = read(checked(rung["menu_decision"]))["key"]
        core = raw["backbone"]
        active = rung["active_rows"]
        backbone = dict(status=core["status"], reset_slots_fixed=core["reset_slots_fixed"],
                        representative_reset_slots_correct=sum(a == b for a, b in zip(
                            truth["q"], prefix_key["q"], strict=True)),
                        fixed_rows=core["rows"], fixed_rows_different=[x for x in core["rows"]
                            if prefix_key["T"][active.index(x)] != truth["T"][x]])
    row_score = row_grades(packet, truth, [options[0] for options in arm]) if arm else None
    read_pass = bool(recovered and recovered["correct_letters"] >= READ_MIN and decision["solver_within_budget"])
    if recovered:
        failure = None if read_pass else "grade below 98% or over CPU budget"
    else:
        failure = decision["terminal_stage"]
    checkpoint(f"GRADE_{tag}", "READ" if read_pass else "MISS", case=tag, read=read_pass,
               recovered=recovered, failure=failure, prefix_checks=prefix_checks, backbone=backbone,
               selected_menu_rows=row_score, wrong_copy_cells=answer.get("copy_diagnostics", {}).get("wrong_copy_cells", []),
               decision=pin(receipt(f"DECISION_{tag}")))
    return read_pass


def reopen_preparation():
    """Resume missing deterministic starts after the helper's inherited CPU slice."""
    interrupted = [tag for tag in REHEARSAL
                   if (load(f"MENU_{tag}") or {}).get("status") == "PROPOSAL_CPU_CAP"
                   and not receipt(f"PREP_CAP_{tag}").exists()]
    if interrupted:
        if receipt("STAGE1").exists():
            shutil.copy2(receipt("STAGE1"), receipt("STAGE1_INITIAL"))
        for tag in interrupted:
            receipt(f"MENU_{tag}").rename(receipt(f"PREP_CAP_{tag}"))
            receipt(f"DECISION_{tag}").rename(receipt(f"PREP_DECISION_{tag}"))
            if receipt(f"GRADE_{tag}").exists():
                receipt(f"GRADE_{tag}").rename(receipt(f"PREP_GRADE_{tag}"))
        checkpoint("PREP_RESUME", "RESUME_UNFINISHED_STARTS", cases=interrupted,
                   rule="Keep every completed proposer start. Rerun the interrupted deterministic start "
                        "from its original seed and finish the 19-start menu within the original rehearsal "
                        "deadline, before the first 1,500 solver CPU-second invocation.")
    return interrupted


def rehearse():
    end = begin("STAGE1", 4800)
    if not receipt("REHEARSAL_INPUTS").exists():
        prepare_rehearsal()
    reopened = reopen_preparation()
    errors = run_group(REHEARSAL, end - 15, sealed=False)
    if not reopened and reopen_preparation():
        errors |= run_group(REHEARSAL, end - 15, sealed=False)
    reads = {tag: grade(tag, read(answer_path(tag))) for tag in REHEARSAL if not tag.endswith("-shuffle")}
    shuffle = load("DECISION_R1-shuffle")
    passed = sum(verdict is True for tag, verdict in reads.items() if tag.startswith("R")) >= 2 and bool(
        shuffle and shuffle["keyless"] and shuffle["solver_within_budget"])
    available = [load(f"DECISION_{tag}") for tag in REHEARSAL if receipt(f"DECISION_{tag}").exists()]
    stage_awake = round(awake() - (load("START")["awake_origin"] + load("STAGE1_START")["awake_seconds"]), 3)
    case_cpu = {part: round(sum(row[part + "_cpu_seconds"] for row in available), 6)
                for part in ("solver", "proposal", "root")}
    measured_threads = [proposal["timing"]["peak_sampled_threads"]
                        for tag in REHEARSAL if receipt(f"MENU_{tag}").exists() and tag != "EN0-600"
                        for proposal in load(f"MENU_{tag}")["proposals"]]
    checkpoint("STAGE1", "PASS" if passed else "GATE_CLOSED", reads=reads,
               power_pilot=dict(awake_seconds=stage_awake, worker_cpu_seconds=case_cpu,
                                worker_cpu_per_awake_second=round(sum(case_cpu.values()) / stage_awake, 6),
                                concurrent_case_limit=2, peak_observed_threads_per_proposal=max(measured_threads, default=0)),
               shuffle_keyless=bool(shuffle and shuffle["keyless"]), errors=errors,
               decisions={tag: pin(receipt(f"DECISION_{tag}")) for tag in REHEARSAL
                          if receipt(f"DECISION_{tag}").exists()},
               scripts=code_pins("se1935_run.py", "se1935_sources.py"))


def preregister():
    begin("STAGE2")
    assert load("STAGE1")["status"] == "PASS"
    assert not VAULT.exists()
    freeze = read(DECLARATION)
    checkpoint("PANEL_DESIGN", "FROZEN_BEFORE_DRAW", reader="ff1930-v2",
               freeze=pin(DECLARATION), native=freeze["native"], inherited_binary=freeze["inherited_binary"],
               code=[*freeze["code"], *code_pins("se1935_run.py", "se1935_sources.py",
                                               "sj1902_watchdog.py", "sj1902_run.py")],
               generator=pin(receipt("GENERATOR")), books=pin(receipt("SOURCES")),
               rehearsal=pin(receipt("STAGE1")), cases=PANEL,
               supply="600 seeded random prefix letters followed by unchanged 1873 one-hop copy ties",
               observation="Supplied sites, original and copy letters, and fixed W4 row 0",
               draws="Fresh independent 128-bit deck, prefix-allocation and shuffle seeds per reserved book.",
               control="Each matched window-preserving glyph shuffle builds its own 19-start Arm A menu.",
               budget=dict(solver_cpu_per_case=CASE_CPU, proposer_cpu_per_case=MENU_CPU, root_cpu=ROOT_CPU,
                           case_workers=2, hard_awake=14400, cutoff_ladder=freeze["cutoff_ladder"],
                           menu_cpu_per_cutoff=freeze["menu_cpu_limit"],
                           backbone_cpu=freeze["backbone_cpu_limit"],
                           frontier_profile_cpu=freeze["profile_cpu_limit"]),
               read_rule="At least 1,007 of 1,027 letters agree with the plant. All other differences "
                         "must re-encrypt the same ciphertext under the recovered legal key, across all nine messages.",
               verdict_rule="At least three of four reads plus every matched shuffle keyless. "
                            "Every shuffle receives the same full case allowance. Exhaustion of all three prefix "
                            "menus can end its run. A cap, incomplete run or conditional frontier alone fails the rule.",
               lift_rule="Verify pinned decision files for all eight cases on origin main before chmod u+r. "
                         "A vault size or SHA-256 mismatch voids the panel. Relock in all cases.",
               owner_gate_credit=False)
    code = [SCRIPT, ROOT / "scripts/se1935_sources.py"]
    commit = push("Preregister fresh English W4 step 1935 sealed panel design", [OUT, *code])
    assert confirm_pushed(receipt("PANEL_DESIGN")) == commit
    checkpoint("PANEL_DESIGN_PUSH", "ON_ORIGIN_MAIN", commit=commit)


def seal_packets():
    end = begin("STAGE2")
    design = load("PANEL_DESIGN")
    assert confirm_pushed(receipt("PANEL_DESIGN")) == load("PANEL_DESIGN_PUSH")["commit"]
    assert not VAULT.exists()
    books = load("SOURCES")["selected"]
    packets, answers = {}, {}
    entropy = SystemRandom()
    for tag in LABELS[3:]:
        sufficient_time(end)
        entries, answer = draw(tag, books[tag], [entropy.getrandbits(128) for _ in range(3)], True)
        packets.update(entries)
        answers[tag] = answer
    assert len({packet["packet"]["sha256"] for packet in packets.values()}) == len(packets)
    write(VAULT, answers)
    vault = pin(VAULT)
    VAULT.chmod(0)
    assert VAULT.stat().st_mode & 0o777 == 0
    checkpoint("PROTOCOL", "FROZEN_AND_LOCKED", design=pin(receipt("PANEL_DESIGN")),
               design_commit=load("PANEL_DESIGN_PUSH")["commit"],
               verdict_rule=design["verdict_rule"], lift_rule=design["lift_rule"], budget=design["budget"],
               native=design["native"], packets=packets, vault=vault, cases=PANEL)
    commit = push("Freeze and pin step 1935 English W4 packets and vault",
                  [receipt("PROTOCOL"), receipt("PANEL_DESIGN_PUSH")])
    assert confirm_pushed(receipt("PROTOCOL")) == commit
    checkpoint("PROTOCOL_PUSH", "ON_ORIGIN_MAIN", commit=commit)


def trusted_protocol():
    protocol = load("PROTOCOL")
    assert confirm_pushed(receipt("PROTOCOL")) == load("PROTOCOL_PUSH")["commit"]
    assert VAULT.stat().st_mode & 0o777 == 0 and not os.access(VAULT, os.R_OK)
    for spec in (*load("PANEL_DESIGN")["code"], protocol["native"],
                 load("PANEL_DESIGN")["inherited_binary"], protocol["design"]):
        verify(spec)
    for spec in protocol["packets"].values():
        verify(spec["packet"])
        verify(spec["mask"])
    return protocol


def blind_solve():
    end = begin("STAGE2")
    protocol = trusted_protocol()
    errors = run_group(protocol["cases"], end, sealed=True)
    decisions = {tag: pin(receipt(f"DECISION_{tag}")) for tag in protocol["cases"]
                 if receipt(f"DECISION_{tag}").exists()}
    complete = set(decisions) == set(protocol["cases"]) and not errors
    checkpoint("STAGE2", "ALL_DECISIONS_SEALED" if complete else "INCOMPLETE",
               decisions=decisions, errors=errors, vault_locked=VAULT.stat().st_mode & 0o777 == 0)
    commit = push("Seal step 1935 English W4 blind decisions", [OUT])
    assert all(confirm_pushed(checked(spec)) == commit for spec in decisions.values())
    checkpoint("STAGE2_PUSH", "ON_ORIGIN_MAIN", commit=commit, all_decisions=complete)
    if not complete:
        raise RuntimeError("Incomplete sealed panel. Vault remains locked.")


def lift_and_grade():
    begin("STAGE3")
    protocol = trusted_protocol()
    stage2 = load("STAGE2")
    push_record = load("STAGE2_PUSH")
    assert push_record["all_decisions"] and stage2["status"] == "ALL_DECISIONS_SEALED"
    decisions = stage2["decisions"]
    assert set(decisions) == set(protocol["cases"])
    commit = push_record["commit"]
    assert confirm_pushed(receipt("STAGE2")) == commit
    assert all(confirm_pushed(checked(spec)) == commit for spec in decisions.values())
    VAULT.chmod(0o400)
    try:
        try:
            verify(protocol["vault"])
        except ValueError:
            checkpoint("LIFT", "VOID_DIGEST_MISMATCH", decision_commit=commit, vault=protocol["vault"])
            raise
        answers = read(VAULT)
    finally:
        VAULT.chmod(0)
    checkpoint("LIFT", "DIGEST_VERIFIED_AND_RELOCKED", decision_commit=commit, vault=protocol["vault"])
    reads = {tag: grade(tag, answers[tag]) for tag in LABELS[3:]}
    shuffles = {tag: load(f"DECISION_{tag}")["keyless"] and load(f"DECISION_{tag}")["solver_within_budget"]
                for tag in protocol["cases"] if tag.endswith("-shuffle")}
    checkpoint("STAGE3", "PASS" if sum(reads.values()) >= 3 and all(shuffles.values()) else "FAIL",
               reads=reads, shuffles=shuffles, decision_commit=commit, owner_gate_credit=False)


def main():
    action = sys.argv[1]
    if action == "worker":
        ties.WORK = WORK
        ties.worker(*sys.argv[2:])
        return
    environment(WORK / "tmp")
    if action == "case":
        tag, deadline, sealed = sys.argv[2:]
        run_case(tag, float(deadline), bool(int(sealed)))
    elif action == "intake":
        prepare_frozen()
        assert load("SOURCES")["status"] == "RESERVED"
        checkpoint("STAGE0", "PASS", replay=pin(receipt("REPLAY")), sources=pin(receipt("SOURCES")),
                   generator=pin(receipt("GENERATOR")), free_disk_bytes=free_disk())
    else:
        {"rehearse": rehearse, "preregister": preregister, "seal": seal_packets,
         "blind": blind_solve, "lift": lift_and_grade}[action]()


if __name__ == "__main__":
    main()
