"""Run the synthetic W4 frontier checks in step 1930's own workspace."""
from pathlib import Path
import shutil
import sys
from unittest.mock import patch

import ff1926_intake as intake
import ff1926_run as frozen
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/frontiers_1930_20261127"
WORK = OUT / "generated"
HIST = ROOT / "results/frontierfirst_1926_20261127"
SEAL = ROOT / "results/sealjm_1902_20261127"
FINNISH = tuple(f"S{i}{suffix}" for suffix in ("", "-shuffle") for i in range(1, 5))
BACKBONE = ROOT / "results/prefixfirst_1924_20261127/pf1924_EN1-600_d4_BACKBONE.json"
V1 = ROOT / "generated/frontierfirst_1926/ff1926_frontier"
V2 = WORK / "fr1930_frontier"
SCRIPT = Path(__file__).resolve()


def folder(label):
    path = WORK / label
    path.mkdir(parents=True, exist_ok=True)
    return path


def receipt(label):
    return OUT / f"{label}.json"


def checkpoint(label, **fields):
    result = dict(utc=utc(), awake_seconds=round(awake() - read(receipt("START"))["awake_origin"], 3),
                  **fields)
    write(receipt(label), result)
    print(label, result.get("status"), result["awake_seconds"], flush=True)
    return result


def begin(stage, seconds):
    existing = read(receipt(f"STAGE{stage}_START"))
    if existing:
        end = existing["awake_deadline"]
    else:
        origin = read(receipt("START"))["awake_origin"]
        end = min(origin + 4 * 3600 - 120, (origin if stage == 0 else awake()) + seconds)
        checkpoint(f"STAGE{stage}_START", status="RUNNING", awake_deadline=end,
                   stage_awake_cap=seconds, disk_free_bytes=free_disk())
    if awake() >= end:
        raise TimeoutError(f"Stage {stage} awake limit")
    return end


def expand(key, packet):
    reset, rows = key["starting_deck"], key["moves"]
    moves = list(intake.full_rows(packet["n"], enumerate(rows)).values())
    words = []
    for message in packet["ciphertext"]:
        body = []
        deck = reset[:]
        for glyph in message:
            x = packet["sites"].index(deck.index(glyph))
            body.append(x)
            rotated = deck[1:] + deck[:1]
            deck = [rotated[i] for i in moves[x]]
        words.append(body)
    return dict(q=reset, T=moves, plaintext=words)


def english_inputs():
    packet = intake.load(intake.archived_inputs("EN1-600")[0])
    backbone = read(BACKBONE)
    reset = [v for _, v in backbone["recovered_starting_slots"]]
    fixed = intake.full_rows(packet["n"], backbone["recovered_moves"])
    return packet, reset, fixed


def oracle_inputs():
    packet, _, fixed = english_inputs()
    truth = intake.load(intake.answer_spec("EN1-600"))
    dropped = intake.rank_rows(packet)[0][:4]
    clamps = {x: intake.support(truth["T"][x])
              for x in set(range(packet["a"])) - set(dropped) - set(fixed)}
    return packet, truth, frozen.modes(packet, fixed, clamps), intake.oracle_policy(truth, dropped)


def reader_scope(engine):
    return patch.multiple(frozen, folder=folder, ENGINE=engine)


def stage0():
    if not receipt("START").exists():
        write(receipt("START"), dict(utc=utc(), awake_origin=awake(), step=1930,
                                     hard_awake_seconds=14400, workers=2))
    end = begin(0, 1200)
    archive = read(HIST / "ff1926_FREEZE.json")
    assert archive["version"] == "ff1926-v1"
    pins = [verify(spec) for spec in archive["code"] + archive["binaries"]]
    from pysat import __version__
    assert __version__ == read(intake.JM / "jm1896_FREEZE.json")["solver"]["pysat_version"]
    packet = intake.load(archive["cases"]["FA-480"]["packet"])
    archived = read(HIST / "ff1926_FROZEN_FA-480.json")["result"]
    witness = expand(archived["replay_key"], packet)
    assert witness == intake.load(archived["witness"])
    fa = intake.audit(packet, witness)
    assert fa["messages"] == 9 and fa["letters"] == 1027

    packet, truth, policy, handoff = oracle_inputs()
    with reader_scope(V1), patch.object(intake, "folder", folder):
        replay, key = frozen.search(packet, truth["q"], policy, "intake_oracle", 120, end, handoff)
    historical = read(HIST / "ff1926_STAGE1.json")["oracle"]
    assert key and frozen.sparse_key(key) == historical["replay_key"]
    grade = frozen.grade(packet, key, truth)
    assert grade["read"] and grade["correct_letters"] == 1022
    assert replay["frontier_search"]["move_tests"] == historical["frontier_search"]["move_tests"]
    assert replay["cpu_seconds"] < 60, replay["cpu_seconds"]
    checkpoint("STAGE0", status="PASS", frozen=pin(HIST / "ff1926_FREEZE.json"),
               verified=pins, fa_replay=fa, oracle_grade=grade,
               oracle_cpu_seconds=replay["cpu_seconds"], reference_cpu_seconds=historical["cpu_seconds"],
               oracle_move_tests=replay["frontier_search"]["move_tests"],
               oracle_order=replay["frontier_search"]["order"])


def menu_spec(tag):
    return read(SEAL / f"MENU_{tag}.json")["choices"]["arms"]["A"]["input"]


def archived_packets():
    return read(SEAL / "PROTOCOL.json")["packets"]


def regenerate_menu(tag, spec, end):
    """Rebuild the archived menu byte-for-byte through its original proposal entry points."""
    import os

    import sj1902_run as blind
    from sj1902_watchdog import sampled_cpu

    historical = menu_spec(tag)
    if (ROOT / historical["path"]).is_file():
        return verify(historical), 0.0
    plant = tag.removesuffix("-shuffle")
    if plant != tag:
        cached = read(receipt(f"MENU_{plant}"))
        if cached and cached["menu"]["sha256"] == historical["sha256"]:
            return verify(historical, ROOT / cached["menu"]["path"]), 0.0
    scratch = folder(f"menu_{tag}")
    destination = scratch / "inputs" / f"jm1896_sj1902_{tag}.menu-A.json"
    if destination.is_file():
        return verify(historical, destination), read(scratch / "regeneration.json")["cpu_seconds"]
    assets = scratch / "assets"
    assets.mkdir(exist_ok=True)
    archive = read(SEAL / "PROTOCOL.json")
    for name, item in read(intake.JM / "jm1896_FREEZE.json")["assets"].items():
        shutil.copy2(ROOT / verify(item)["path"], assets / name)
        verify(archive["assets"][name], assets / name)
    verify(spec["mask"])
    environment(scratch / "tmp")
    with (patch.multiple(blind, WORK=scratch, OUT=scratch, SCRIPT=SCRIPT, RESERVE=4),
          patch.object(blind.intake, "remaining", lambda: end - awake()),
          patch.object(blind.joint.prior.paired, "task_info", sampled_cpu),
          patch.dict(os.environ, FR1930_MENU_WORK=str(scratch))):
        blind.configure()
        runner = blind.joint.prior.runner
        stock_collect = runner.collect_parallel

        def serial(tags, launch, accept):
            return stock_collect(tags, launch, accept, workers=1)

        name = blind.start_id(tag)
        root_checkpoint = scratch / "root.json"
        entry = read(root_checkpoint)
        if entry is None:
            entry = blind.joint.prior.prepare(name, spec)
            expected = read(SEAL / f"ROOT_{tag}.json")["entry"]
            for field in ("domains", "prefix", "evidence"):
                verify(expected[field], ROOT / entry[field]["path"])
            write(root_checkpoint, entry)
        with patch.object(runner, "collect_parallel", serial):
            proposals = blind.joint.prior.paired.proposals({name: entry}, "fr1930")[name]
        if proposals["status"] != "COMPLETE":
            raise RuntimeError(f"{tag} proposal reproduction: {proposals['status']}")
        blind.joint.domains(name, intake.load(spec["packet"]), intake.load(spec["mask"])["mask"], proposals)
    menu = verify(historical, destination)
    cpu_seconds = sum(r["timing"]["cpu_seconds"] for r in proposals["rows"]) + entry["root_timing"]["cpu_seconds"]
    write(scratch / "regeneration.json", dict(menu=menu, cpu_seconds=cpu_seconds,
                                               source=historical, proposals=proposals["completed"]))
    return menu, cpu_seconds


def historic_rows(tag):
    case = tag.removesuffix("-shuffle")
    d = read(SEAL / "STAGE2.json")["decks"][case]["diagnostic"]
    return dict(replay_critical_menu_misses=d["missing_union_without_one_row_replay"],
                wrong_held_rows=d["unflagged_wrong_rows"],
                raw_planted_moves_missing=d["planted_rows_missing_from_union"])


def part_times(result):
    finish = result.get("finish", {})
    return dict(menu=sum(r["menu_cpu_seconds"] for r in result["rungs"]),
                backbone=result.get("backbone", {}).get("cpu_seconds", 0),
                frontier=result.get("profile", {}).get("cpu_seconds", 0),
                finish=finish.get("cpu_seconds", result.get("cd1917", {}).get("solver_cpu_seconds", 0)))


def run_case(tag, spec, menu, engine, label, end, *, prepare_cpu=0):
    free_disk()
    packet, domains = intake.load(spec["packet"]), intake.load(menu)
    with reader_scope(engine), patch.object(intake, "folder", folder):
        result, key = frozen.decode_case(packet, domains, label, 1500, end)
    result["cpu_by_part"] = part_times(result)
    if key:
        result["terminal_stage"] = "full replay"
    elif not result.get("d"):
        result["terminal_stage"] = "prefix menus"
    elif not result.get("profile"):
        result["terminal_stage"] = "backbone"
    elif not result.get("finish"):
        result["terminal_stage"] = "frontier"
    else:
        result["terminal_stage"] = "finish"
    result["effective_supply"] = sum(x is not None for body in packet["crib"] for x in body)
    if tag.startswith("S"):
        known = historic_rows(tag)
        for rung in result["rungs"]:
            rung["1902_rows_dropped"] = {
                k: sorted(set(values) & set(rung["dropped"])) for k, values in known.items()
            }
        result["1902_rows"] = known
    if key:
        witness = folder(label) / "witness.json"
        write(witness, key)
        result["witness"] = pin(witness)
        result["replay_key"] = frozen.sparse_key(key)
    checkpoint(label, status=result["status"], tag=tag, packet=spec["packet"], menu=menu,
               menu_regeneration_cpu_seconds=prepare_cpu, result=result)
    if key and "-shuffle" not in tag:
        if tag in FINNISH:
            from fr1930_grade import grade_opened
            grade = grade_opened(tag, packet, key)
        else:
            grade = frozen.grade(packet, key, intake.load(intake.answer_spec(tag)))
        if result["solver_cpu_seconds"] > 1500:
            grade.update(read=False, readable_grade="OVER_CASE_BUDGET")
        checkpoint(f"{label}_GRADE", status=grade.get("readable_grade", grade["read"]), grade=grade)
    return result


def transfer_case(tag, end):
    spec = archived_packets()[tag]
    menu, prep = regenerate_menu(tag, spec, end)
    checkpoint(f"MENU_{tag}", status="VERIFIED", packet=spec["packet"], menu=menu,
               historical_menu=menu_spec(tag), regeneration_cpu_seconds=prep)
    run_case(tag, spec, menu, V1, f"TRANSFER_{tag}", end, prepare_cpu=prep)


def transfer():
    import subprocess
    from collections import deque
    from time import sleep

    assert read(receipt("STAGE0"))["status"] == "PASS"
    end = begin(1, 4500)
    # The pinned Arm A menu is byte-identical within each plant/shuffle
    # pair. Restore it once, then run the unchanged reader separately.
    pending = deque(FINNISH)
    running = {}
    failures = {}
    try:
        while (running or pending) and awake() < end:
            while pending and len(running) < 2:
                tag = pending.popleft()
                if tag.endswith("-shuffle") and tag.removesuffix("-shuffle") in (set(pending) | set(running)):
                    if not receipt(f"MENU_{tag.removesuffix('-shuffle')}").exists():
                        pending.appendleft(tag)
                        break
                if receipt(f"TRANSFER_{tag}").exists():
                    continue
                with (WORK / f"transfer_{tag}.log").open("a") as log:
                    running[tag] = subprocess.Popen(
                        [sys.executable, "-B", SCRIPT, "transfer-case", tag, str(end)],
                        stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
            for tag, process in list(running.items()):
                status = process.poll()
                if status is None:
                    continue
                del running[tag]
                if status:
                    failures[tag] = (WORK / f"transfer_{tag}.log").read_text()[-3500:]
            if running:
                sleep(2)
    finally:
        from os import killpg
        from signal import SIGTERM

        for tag, process in running.items():
            if process.poll() is None:
                killpg(process.pid, SIGTERM)
            process.wait()
            failures[tag] = "Stage 1 awake limit interrupted the case"
    cases = {tag: read(receipt(f"TRANSFER_{tag}")) for tag in FINNISH}
    checkpoint("STAGE1", status="COMPLETE" if all(cases.values()) else "INCOMPLETE",
               cases={tag: pin(receipt(f"TRANSFER_{tag}")) for tag, r in cases.items() if r},
               failures=failures, unstarted=list(pending), cpu_budget_case=1500,
               ladder=[2, 4, 6], source="digest-verified ff1926-v1")

if __name__ == "__main__":
    if sys.argv[1] == "worker":
        import os
        from sj1902_run import ties
        ties.WORK = Path(os.environ["FR1930_MENU_WORK"])
        ties.worker(*sys.argv[2:])
        sys.exit()
    environment(folder("tmp"))
    try:
        if sys.argv[1] == "transfer-case":
            transfer_case(sys.argv[2], float(sys.argv[3]))
        elif sys.argv[1] == "restore-menu":
            tag = sys.argv[2]
            assert tag in FINNISH
            spec, cpu = regenerate_menu(tag, archived_packets()[tag], awake() + 1500)
            print(spec["sha256"], spec["path"], f"restoration CPU seconds: {cpu:.3f}")
        else:
            {"stage0": stage0, "stage1": transfer}[sys.argv[1]]()
    except Exception as error:
        if receipt("START").exists() and sys.argv[1] != "transfer-case":
            checkpoint(f"{sys.argv[1].upper()}_ERROR", status="FAILED", error=repr(error))
        raise
