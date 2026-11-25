"""Pin the frozen W4 reader and run the non-adjacent practice transfer."""
from functools import cache
import os
from shutil import copy2
import sys
from time import sleep

from ft1578_runtime import GIB, ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
import hw1772_runtime
import lw1780_data as data
from lw1780_layout import ASSETS, FLOOR, OUT, WORK, audit, build_root, install, physical
from s83_1739_work import proposal_inputs, proposal_signature
from se1731_panel import checked, confirm_pushed, git, publish
from sw1777_integrity import DRAW, FREEZE, INPUTS, PROTOCOL, good_worker

ARCHIVE = ROOT / "results/sealw4840_1777_20261125"
ARCHIVE_WORK = ROOT / "generated/sealw4840_1777/solve"
V4W = ROOT / "results/sealed83_840_1739_20261124/V4W_FREEZE.json"
ORACLE_CPU = 1500
RESERVE = 300
PLANTS = ("en-A", "fi-A")
ORDER = (*PLANTS, "en-A-shuffle")


@cache
def clock():
    return read(OUT / "START.json")


def remaining():
    return clock()["start_awake"] + clock()["hard_awake_seconds"] - awake()


def checkpoint(name, **fields):
    left = remaining()
    row = dict(utc=utc(), awake_seconds=round(clock()["hard_awake_seconds"]-left, 3),
               remaining_awake_seconds=round(left, 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["awake_seconds"], flush=True)
    return row


def begin(stage):
    if remaining() <= RESERVE:
        raise TimeoutError("Reached the awake time reserved for closeout")
    return checkpoint(stage + "_START", status="RUNNING", free_bytes=free_disk())


def setup():
    environment(WORK / "tmp")
    interruptible()
    hw1772_runtime.frozen.SOLVER = WORK / "logs"
    hw1772_runtime.remaining = remaining

    def command(phase, cap, *args):
        limit = 9 * GIB // 2 if phase == "engine" else 5 * GIB
        runner = (sys.executable, "-B", ROOT / "scripts/lw1780_worker.py", limit, phase, *args)
        launcher = ((ASSETS / "proposal-footprint", limit) if cap is None else
                    (ASSETS / "sh1723_footprint", limit, cap))
        return list(map(str, (*launcher, *runner)))

    hw1772_runtime.frozen.command = command
    install()


def launch(phase, cap, tag, args):
    worker = hw1772_runtime.Worker(tag, phase, cap, args)
    try:
        while (timing := worker.poll()) is None:
            sleep(.5)
    finally:
        if worker.child.returncode is None:
            worker.poll(True)
    good_worker(timing)
    if timing["status"] == "SESSION_LIMIT":
        raise TimeoutError(f"Awake deadline reached during {tag}")
    return timing


def pin_inherited():
    git("fetch", "origin", "main")
    baseline = clock()["origin_main"]
    git("merge-base", "--is-ancestor", baseline, "origin/main")
    assert confirm_pushed(PROTOCOL, baseline) == FREEZE
    assert confirm_pushed(INPUTS, baseline) == DRAW
    archive = ARCHIVE / "STAGE0.json"
    assert confirm_pushed(archive, baseline) == "45c7ba535e3a4444ca246906f1040762f876a8b9"
    previous, frozen = read(archive), read(PROTOCOL)
    assert previous["status"] == "PASS"
    specs = {**previous["verified_code_and_settings"], **{s["path"]: s for s in frozen["code"]}}
    for spec in specs.values():
        verify(spec)
    assert frozen["assets"] == previous["assets"]
    assets = {}
    for name, spec in frozen["assets"].items():
        source = checked(spec)
        if name != "w4-root.dylib":
            target = ASSETS / name
            copy2(source, target)
            assets[name] = verify(spec, target)
    # The panel driver is pinned by the historical Git tree.
    runner = {}
    for suffix in ("panel", "integrity", "grade", "closeout"):
        path = ROOT / "scripts" / f"sw1777_{suffix}.py"
        confirm_pushed(path, baseline)
        runner[path.name] = pin(path)
    generator = {}
    for name in ("nj1775_model", "el1774_model", "cz1759_packets", "cz1760_packets"):
        path = ROOT / "scripts" / f"{name}.py"
        confirm_pushed(path, baseline)
        generator[path.name] = pin(path)
    confirm_pushed(data.FRAME, baseline)
    assert tuple(map(tuple, frozen["phases"])) == hw1772_runtime.frozen.PHASE_CAPS
    assert tuple(frozen["start_order"]) == hw1772_runtime.STARTS and len(frozen["start_order"]) == 19
    assert tuple(frozen["cuts"]) == hw1772_runtime.CUTS and sum(frozen["cuts"]) == 840
    assert ORACLE_CPU == frozen["reader_cpu"] == hw1772_runtime.frozen.READ_CPU
    checkpoint("PINS", status="VERIFIED", baseline=baseline, frozen=pin(PROTOCOL), intake=pin(INPUTS),
               prior_verification=pin(archive), code_pins=specs, runner=runner, generator=generator,
               frame=pin(data.FRAME), inherited_assets=assets, adapted_root=build_root())


def export_root(tag, packet):
    path = WORK / "inputs" / f"{tag}.root.json"
    timing = launch("root", 100, f"{tag}-root", ("B", packet, path))
    root = read(path)
    assert timing["status"] == "FINISHED" and root["root_complete"], timing
    return path, timing


def floor_check():
    record = ARCHIVE / "DECISION_fi1.json"
    confirm_pushed(record, clock()["origin_main"])
    archived = read(record)
    packet = checked(archived["packet"])
    old_root = checked(read(INPUTS)["inputs"]["fi1"]["root"])
    raw_packet = read(packet)
    assert raw_packet["sites"] == FLOOR
    root, root_cpu = export_root("floor-fi1", packet)
    assert root.read_bytes() == old_root.read_bytes()
    chosen = archived["selection"]
    output = WORK / "solve/floor-fi1.repair.json"
    timing = launch("repair", 360, "floor-fi1-repair", ("B", packet, root,
                    checked(chosen["proposal"]), checked(chosen["soft"]), output,
                    awake() + 720, os.getpid()))
    original = read(checked(archived["phased_trials"][0]["output"]))
    got = read(output)
    stable = lambda row: {k: v for k, v in row.items() if k not in {"awake_seconds", "events"}}
    expected, actual = (WORK / "solve" / f"floor-fi1.{part}.json" for part in ("expected", "actual"))
    write(expected, stable(original))
    write(actual, stable(got))
    assert actual.read_bytes() == expected.read_bytes()
    decision = dict(archived)
    decision["status"] = "CERTIFIED" if got["status"] == "LEGAL_KEY" else got["status"]
    witness = WORK / "solve/floor-fi1.witness.json"
    write(witness, got["key"])
    assert witness.read_bytes() == checked(archived["witness"]).read_bytes()
    from fp1737_checks import pre_read
    from sc1409_replay_io import text_hash
    guess = read(checked(chosen["proposal"]))
    decision.update(replay=physical(raw_packet, got["key"]) | {"text_sha256": text_hash(got["key"]["plaintext"])},
                    pre_read=pre_read(raw_packet, guess), supplied_replay=guess["prefix_hits"])
    decision["letters_proposed"] = decision["replay"]["letters"]
    decision["hidden_letters_proposed"] = decision["letters_proposed"] - guess["prefix_hits"]
    comparison = WORK / "solve/floor-fi1.decision-with-archived-metadata.json"
    write(comparison, decision)
    assert comparison.read_bytes() == record.read_bytes()
    return dict(status="PASS", key_bytes_equal=True, root_bytes_equal=True, reader_decision_bytes_equal=True,
                report_bytes_equal_with_archived_run_metadata=True, runtime_fields_excluded=["awake_seconds", "events"],
                timing=timing, root_timing=root_cpu, witness=pin(witness), decision=pin(actual),
                archived_decision=pin(record), proposal=chosen["proposal"])


def query(tag, packet, domains, guess, freed=()):
    output = WORK / "solve" / f"{tag}.query.json"
    timing = launch("query", ORACLE_CPU, tag, (packet, domains, guess, output,
                    awake() + min(2 * ORACLE_CPU, remaining()-RESERVE), os.getpid(), *freed))
    result = read(output) or dict(status=timing["status"], key=None)
    return result, dict(status=result["status"], method=result.get("method"), timing=timing,
                        output=pin(output) if output.exists() else None, rows_freed=list(freed))


def oracle(tag, packet, key, excluded):
    # Leave the reset deck entirely unknown, both in the packet and the phase hint.
    path = WORK / "inputs" / f"{tag}.oracle.packet.json"
    write(path, packet | {"names": [], "moves": list(enumerate(key["T"]))})
    domains, root_timing = export_root(f"{tag}.oracle", path)
    report = dict(root=pin(domains), root_timing=root_timing, planted_rows_outside_frozen_law=excluded,
                  supplied_reset_names=0)
    if not read(domains)["root_consistent"]:
        return report | dict(status="PROVED_KEYLESS_WITH_PLANTED_ROWS", read_cpu_seconds=0)
    count = audit(path, key, read(domains))
    guess = WORK / "inputs" / f"{tag}.oracle.guess.json"
    write(guess, dict(q=list(range(packet["n"])), T=key["T"]))
    result, receipt = query(tag + "-true-rows", path, domains, guess)
    if result["key"]:
        receipt["grade"] = data.grade(packet, result["key"], key)
    return report | receipt | dict(root_masks_allowing_plant=count,
                                   read_cpu_seconds=receipt["timing"]["cpu_seconds"])


def stage0():
    control_seeds = {"control-en": 1780000011, "control-fi": 1780000022}
    phase = "pin inherited files"
    try:
        pin_inherited()
        phase = "FI1 floor regression"
        checkpoint("FLOOR_REPLAY", **floor_check())
        phase = "fresh public books and two known-key replays"
        sources = data.books()
        checkpoint("BOOKS", status="VERIFIED", **sources)
        practice = data.practice(sources["books"])
        controls = {}
        for tag, master in control_seeds.items():
            book = sources["books"][tag[-2:]]
            packet, key, evidence = data.draw(practice, book, master, hw1772_runtime.CUTS)
            packet_path = WORK / "inputs" / f"{tag}.packet.json"
            answer = WORK / "evaluator" / f"{tag}.answer.json"
            write(packet_path, packet)
            write(answer, key)
            answer.chmod(0o600)
            controls[tag] = evidence | dict(public_seed=master, packet=pin(packet_path), answer=pin(answer))
        checkpoint("ROUND_TRIPS", status="PASS", controls=controls)
        phase = "English planted-rows oracle"
        english = controls["control-en"]
        control = oracle("control-en", read(checked(english["packet"])), read(checked(english["answer"])),
                         english["rows_excluded_by_frozen_no_double_predicate"])
        checkpoint("CONTROL_ORACLE", **control)
        assert control["status"] == "SAT" and control["read_cpu_seconds"] <= ORACLE_CPU, control["status"]
        checkpoint("STAGE0", status="PASS", pins=pin(OUT / "PINS.json"), floor=pin(OUT / "FLOOR_REPLAY.json"),
                   replay=pin(OUT / "ROUND_TRIPS.json"), oracle=pin(OUT / "CONTROL_ORACLE.json"))
    except BaseException as error:
        checkpoint("STAGE0", status="FAIL", phase=phase, reason=repr(error))
        raise


if __name__ == "__main__":
    setup()
    assert sys.argv[1:] == ["stage0"]
    stage0()
