"""Measure the frozen Finnish W4 readers and proposal starts for step 1938."""

from datetime import datetime, timezone
from pathlib import Path
from shutil import copy2
import sys
from unittest.mock import patch

import sf1934_run as inherited
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from se1731_panel import checked, confirm_pushed, git

OUT = ROOT / "results/sealff600b_1938_20261127"
WORK = OUT / "generated"
OLD = inherited.OUT
OLD_WORK = inherited.WORK
LANE2 = ROOT.parent / "NoitaEyePuzzle-lane2"
LANE3 = ROOT.parent / "NoitaEyePuzzle-lane3"
V2_FREEZE = ROOT / "results/frontiers_1930_20261127/FREEZE.json"
V2_REV = "7bd0ba818"
SCRIPT = Path(__file__).resolve()
START_UTC = "2026-11-27T16:09:35+00:00"
LIMIT = 14400
RESERVE = 240
PROPOSAL_CPU = 2400
FF_CPU = 1000
TOTAL_CPU = 1500
joint = inherited.joint
runner = joint.prior.runner
P19 = runner.STARTS
P18 = tuple(index for index in P19 if index != P19[-1])
assert len(P19) == 19 and len(P18) == 18


def receipt(label):
    return OUT / f"{label}.json"


def remaining():
    start = read(receipt("START"))
    return start["awake_origin"] + LIMIT - awake()


def checkpoint(label, status, **fields):
    record = dict(utc=utc(), awake_seconds=round(LIMIT - remaining(), 3),
                  remaining_awake_seconds=round(remaining(), 3), status=status, **fields)
    write(receipt(label), record)
    print(label, status, record["awake_seconds"], flush=True)
    return record


def begin(label):
    if remaining() <= RESERVE:
        raise TimeoutError(f"Awake closeout reserve before {label}")
    checkpoint(f"{label}_START", "RUNNING", free_bytes=free_disk())


def setup():
    environment(WORK / "tmp")
    for name in ("assets", "inputs", "packets", "evaluator", "logs", "solve"):
        (WORK / name).mkdir(exist_ok=True)
    (WORK / "evaluator").chmod(0o700)
    if not receipt("START").exists():
        elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(START_UTC)).total_seconds()
        write(receipt("START"), dict(utc=START_UTC, awake_origin=awake() - elapsed,
                                     hard_awake_seconds=LIMIT, clock="CLOCK_UPTIME_RAW", workers=2))


def wiring():
    return patch.multiple(inherited, WORK=WORK, OUT=OUT, SCRIPT=SCRIPT,
                          remaining=remaining, RESERVE=RESERVE, PROPOSAL_CPU=PROPOSAL_CPU)


def configure():
    with wiring():
        inherited.configure()


def copy_verified(spec, source, destination):
    verify(spec, source)
    copy2(source, destination)
    return verify(spec, destination)


def assets():
    from jm1896_toys import checks
    from pysat import __version__

    old_stage = read(OLD / "STAGE0.json")
    old_build = read(checked(old_stage["build"]))
    assert confirm_pushed(checked(old_stage["build"]))
    v2 = read(V2_FREEZE)
    assert confirm_pushed(V2_FREEZE, V2_REV) == git("rev-parse", V2_REV).stdout.decode().strip()
    assert confirm_pushed(V2_FREEZE) == confirm_pushed(V2_FREEZE, V2_REV)
    verify(pin(V2_FREEZE), LANE2 / V2_FREEZE.relative_to(ROOT))
    assert v2["version"] == "ff1930-v2"
    assert confirm_pushed(checked(old_build["frontier_freeze"]), inherited.FF_REV) == inherited.FF_REV
    assert confirm_pushed(checked(old_build["arm_freeze"]), inherited.JM_REV) == inherited.JM_REV
    assert __version__ == old_build["pysat_version"]
    code = {spec["path"]: verify(spec) for spec in old_build["code"] + v2["code"]}
    binaries = {name: copy_verified(spec, checked(spec), WORK / "assets" / name)
                for name, spec in old_build["assets"].items()}
    verify(v2["inherited_binary"], WORK / "assets/cd1917_search")
    for name, spec in (("fr1930_frontier", v2["native"]),
                       ("fr1930_frontier.cpp", code["scripts/fr1930_frontier.cpp"])):
        binaries[name] = copy_verified(spec, LANE2 / spec["path"], WORK / "assets" / name)
    detector = copy_verified(old_build["detector"], checked(old_build["detector"]),
                             WORK / "assets/copy-detector.dylib")
    assert tuple(read(inherited.JM_FREEZE)["archived_proposer"]) == P19
    toy = checks()["singleton"]
    assert toy["letters"] == 115 and toy["plaintext_match"]
    return checkpoint("ASSETS", "VERIFIED", code=list(code.values()), assets=binaries,
                      detector=detector, trial_build=old_stage["build"], v2_freeze=pin(V2_FREEZE),
                      v1_freeze=old_build["frontier_freeze"], arm_freeze=old_build["arm_freeze"],
                      known_key_toy=toy, pysat_version=__version__)


def frontier_read(case, spec, domain, engine, budget, end):
    with wiring(), patch.object(inherited, "SCRIPT", SCRIPT):
        # The wrapper passes the engine through the case label to the child.
        return inherited.frontier_read(f"{engine}__{case}", spec, domain, budget, end)


def frontier_child(packet_path, menu_path, output, case, cap, end):
    engine = case.split("__", 1)[0]
    original = inherited.configure_frontier

    def use_engine():
        original()
        inherited.frontier.ENGINE = WORK / "assets" / engine

    with wiring(), patch.object(inherited, "configure_frontier", use_engine):
        inherited.run_frontier(packet_path, menu_path, output, case, float(cap), float(end))


def certify(packet, truth, key):
    with wiring():
        return inherited.certify(packet, truth, key)


def replay():
    archived = read(checked(read(OLD / "STAGE0.json")["regression"]))
    old_menu = read(OLD / "MENU_FB-600.json")["choices"]["arms"]["A"]["input"]
    assert old_menu == archived["menu"]
    spec = {"packet": archived["packet"], "mask": archived["mask"]}
    verify(spec["mask"])
    raw = read(WORK / "solve/fr1930_frontier__FB-600.frontier.json")
    if raw is None:
        result, key = frontier_read("FB-600", spec, old_menu, "fr1930_frontier", FF_CPU,
                                    awake() + min(remaining() - RESERVE, 1200))
    else:
        result, key = raw["result"], raw["key"]
        result["reported_phase_cpu_seconds"] = result["solver_cpu_seconds"]
        result["solver_cpu_seconds"] = max(result["solver_cpu_seconds"],
                                          raw["process_tree_cpu_seconds"])
        assert result["solver_cpu_seconds"] <= FF_CPU
    packet = read(checked(spec["packet"]))
    truth_spec = read(inherited.ARCHIVE / "jm1896_INTAKE.json")["decks"]["FB"]["truth"]
    truth = read(verify(truth_spec, OLD_WORK / "evaluator/FB-600.opened.json")["path"])
    grade = certify(packet, truth, key) if key else None
    passed = bool(grade and grade["read"])
    if key:
        write(WORK / "solve/FB-600.witness.json", key)
    checkpoint("FB600_REPLAY", "PASS" if passed else "FAIL", result=result, grade=grade,
               packet=spec["packet"], menu=old_menu,
               witness=pin(WORK / "solve/FB-600.witness.json") if key else None)
    return passed


def intake():
    from sb1938_sources import audit

    if not receipt("STAGE0_START").exists():
        begin("STAGE0")
    if not receipt("ASSETS").exists():
        assets()
    if not replay():
        checkpoint("STAGE0", "FAIL", replay=pin(receipt("FB600_REPLAY")))
        return False
    sources = audit()
    checkpoint("STAGE0", "PASS", replay=pin(receipt("FB600_REPLAY")), assets=pin(receipt("ASSETS")),
               sources=pin(receipt("SOURCES")), editions={tag: book["id"]
                                                          for tag, book in sources["selected"].items()})
    return True


def main():
    stage, *args = sys.argv[1:]
    if stage == "worker":
        import wr1784_rule
        import wr1784_worker

        wr1784_rule.WORK = WORK
        wr1784_rule.ASSETS = WORK / "assets"
        wr1784_rule.SOUND_ROOT = wr1784_rule.ASSETS / "sound-root.dylib"
        return wr1784_worker.main(*args)
    if stage == "frontier":
        return frontier_child(*args)
    setup()
    if stage == "intake":
        try:
            return 0 if intake() else 1
        except Exception as error:
            checkpoint("STAGE0_ERROR", "FAILED", error=repr(error))
            raise
    raise ValueError(stage)


if __name__ == "__main__":
    sys.exit(main())
