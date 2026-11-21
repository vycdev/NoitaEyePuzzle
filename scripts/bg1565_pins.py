"""Pin and reproduce the frozen components of the synthetic blind tie gate."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys
import time
from unittest.mock import patch

from bg1565_runtime import (OUT, PYTHON, ROOT, SOLVER, WORK, Child, copy_pin, elapsed, local_pin,
                            remaining, setup, stage, verify_local, write)
from sc1409_replay_io import parse, read, text_hash

PINS = OUT / "PINS.json"
GEOMETRY = Path("results/eyegeom_1279_20261110/EYE_GEOMETRY.json")
CONTRACT = Path("results/editcells_1267_20261110/REPAIRED_CONTRACT.json")
OLD = Path("results/coregate360_1551_20261121")
TRIM = Path("results/tietrim360_1554_20261121")
REPAIR = Path("results/tiecorrob360_1558_20261121")
EASY = Path("results/easyplant360_1561_20261121")
OPENED_GATE = Path("results/untiedgate330_1560_20261121")
LANE1 = ROOT.with_name("NoitaEyePuzzle")
REPLAY = WORK / "replay"
EXPORTER = WORK / "root_export"
REPAIR_LIMIT = 5000


def pushed(path, root=ROOT):
    original = subprocess.check_output(
        ["git", "show", f"origin/main:{path}"], cwd=ROOT, timeout=30)
    assert (root / path).read_bytes() == original, path
    return dict(path=str(path), bytes=len(original), sha256=sha256(original).hexdigest())


def canonical(data):
    return sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def checked_child(label, cap, argv, cwd=ROOT, stage0=False):
    limit = min(remaining() - 10, 1500 - elapsed() if stage0 else float("inf"))
    if limit < cap:
        raise TimeoutError(f"Insufficient awake time for {label}")
    log = WORK / "tmp" / f"{label}.log"
    child = Child(cap, lambda _: argv, log, cwd=cwd)
    try:
        while not child.poll():
            time.sleep(.25)
        timing = child.receipt()
        if timing["returncode"] or timing["watchdog"]:
            raise RuntimeError(f"{label}: {timing}\n{log.read_text(errors='replace')[-3000:]}")
        return timing
    finally:
        child.stop("interrupted")


def build_replay():
    for path in (GEOMETRY, Path("scripts/eg1279_priors.py"), *sorted((ROOT / "scripts").glob("tk1310_*.py"))):
        path = path.relative_to(ROOT) if path.is_absolute() else path
        if path.name.startswith("tk1310_") and path.name not in {
                "tk1310_calibrate.py", "tk1310_common.py", "tk1310_generator.py",
                "tk1310_model.py", "tk1310_run.py"}:
            continue
        copy_pin(local_pin(ROOT / path), ROOT / path, REPLAY / path)
    native = REPLAY / "generated/tk1310"
    native.mkdir(parents=True, exist_ok=True)
    builds = {}
    for name in ("detect", "oracle"):
        dest = native / f"{name}.dylib"
        timing = checked_child(f"build-{name}", 90, [
            "clang++", "-O3", "-std=c++17", "-dynamiclib", f"scripts/tk1310_{name}.cpp", "-o", dest],
            stage0=True)
        builds[name] = dict(binary=local_pin(dest), timing=timing)
    return builds


def blind_worker(cipher, output, seed):
    from cr1413_common import definitions
    from pysat.solvers import Minisat22
    sys.path.insert(0, str(REPLAY / "scripts"))
    import tk1310_model

    conflicts = []

    class MeteredMinisat(Minisat22):
        def delete(self):
            if self.minisat:
                conflicts.append(self.accum_stats()["conflicts"])
            super().delete()

    scope = dict(WORK=WORK, REPAIR_LIMIT=REPAIR_LIMIT, sys=sys, patch=patch,
                 read=read, write=write, canonical=canonical)
    definitions(ROOT / "scripts/cr1558_fresh.py", {"blind_child"}, scope)
    with patch.object(tk1310_model, "Minisat22", MeteredMinisat):
        scope["blind_child"](cipher, output, seed)
    repaired = read(output)
    repaired["solver_conflicts"] = sum(conflicts)
    write(output, repaired)


def derive(ciphertext, label, seed, directory, stage0=False):
    from cr1413_common import definitions
    from cr1558_rules import Evidence, pairs

    directory.mkdir(parents=True, exist_ok=True)
    cipher = directory / f"{label}-cipher.json"
    raw = directory / f"{label}-repair.json"
    ties = directory / f"{label}-trim4.json"
    write(cipher, ciphertext)
    timing = checked_child(f"{label}-blind", 600, [
        PYTHON, "-B", Path(__file__), "blind", cipher, raw, seed], stage0=stage0)
    result = read(raw)
    geo = read(ROOT / GEOMETRY)
    groups = Evidence(geo, result["windows"], result["repairs"]).groups("C0")
    scope = dict(defaultdict=defaultdict, combinations=combinations)
    definitions(ROOT / "scripts/tt1554_run.py", {"partition", "support", "trimmed_core"}, scope)
    assert groups == scope["trimmed_core"](geo, result["windows"], result["repairs"], 4)
    assert pairs(groups) <= pairs(result["groups"])
    # The 1560 tie-byte format uses sorted dictionary keys and two-space indentation.
    write(ties, dict(nonsingleton_classes=[group for group in groups if len(group) > 1]))
    status = result["status"]
    status.pop("seconds")
    return groups, dict(ties=local_pin(ties), ciphertext_sha256=text_hash(ciphertext), timing=timing,
                        repair=local_pin(raw), pipeline=status, conflicts=result["solver_conflicts"])


def check_pins():
    import pysolvers

    prior = read(ROOT / OLD / "PINS.json")
    trim = read(ROOT / TRIM / "PINS.json")
    repair = read(ROOT / REPAIR / "PINS.json")
    wanted = {str(GEOMETRY), str(CONTRACT), "scripts/eg1279_priors.py", "scripts/tt1554_run.py",
              "scripts/tt1554_fresh.py", "scripts/cr1558_common.py", "scripts/cr1558_rules.py",
              "scripts/cr1558_fresh.py", "scripts/cr1413_common.py", "scripts/cr1413_prepare.py"}
    frozen = {item["path"]: item for item in prior["frozen"]
              if item["path"] != "results/tiecore360_1549_20261121/CORE_TIES.json"}
    for item in trim["verified"] + repair["verified"]:
        path = item["path"]
        if path in wanted or path.startswith("scripts/tk1310_"):
            assert path not in frozen or frozen[path] == item
            frozen[path] = item
    contracts = read(ROOT / "results/tiecore_1310_20261111/PINS.json")["contracts"]
    for item in contracts:
        if item["path"] == str(CONTRACT):
            frozen[item["path"]] = item
    receipts = [OLD / "PINS.json", TRIM / "PINS.json", REPAIR / "PINS.json",
                Path("results/tiecore_1310_20261111/PINS.json"), OPENED_GATE / "STAGE5_EN0.json",
                OPENED_GATE / "COHORT.json", Path("scripts/ug1560_followup.py"),
                REPAIR / "COHORT.json", EASY / "STAGE1.json"]
    push_pins = [pushed(path, LANE1 if path.parts[0] == "results" and path.parent == OPENED_GATE
                        or path.name == "ug1560_followup.py" else ROOT) for path in receipts]
    generator_sources = {"scripts/cr1558_common.py", "scripts/cr1558_rules.py", "scripts/cr1558_fresh.py"}
    for path in sorted(generator_sources):
        checked = pushed(Path(path))
        if path in frozen:
            assert frozen[path] == checked
        frozen[path] = checked
    assert wanted <= frozen.keys(), wanted - frozen.keys()
    assert prior["seed"] == trim["seed"] == repair["native_seed"] == 1409
    assert str(Path(pysolvers.__file__).resolve()) in frozen and str(PYTHON.resolve()) in frozen
    for spec in frozen.values():
        verify_local(spec)
        if spec["path"].startswith("scripts/"):
            assert spec == pushed(Path(spec["path"]))
    exports = []
    for spec in prior["solver_export"]:
        rel = Path(spec["path"]).relative_to("generated/cg1551/solver")
        if rel.name == "CORE_TIES.json":
            continue
        exports.append(copy_pin(spec, verify_local(spec), SOLVER / rel))
    exporter = copy_pin(prior["exporter"], verify_local(prior["exporter"]), EXPORTER)
    write(PINS, dict(seed=1409, frozen=list(frozen.values()), solver_export=exports,
                     assets=[spec for spec in exports if Path(spec["path"]).parent == SOLVER.relative_to(ROOT) / "assets"],
                     exporter=exporter, pushed_receipts=push_pins))


def replay_control():
    from ds1484_packets import encrypt, legal_row, replay
    from nm1399_run import physical

    old = read(ROOT / REPAIR / "COHORT.json")["plants"]["en0"]
    packet, answer = (verify_local(old[field]) for field in ("packet", "answer"))
    case, key = parse(packet), read(answer)
    assert len(replay(case.packet(), key)) == 1027
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    identity = list(range(case.n))
    for letter, row in enumerate(key["T"]):
        if row == identity or not legal_row(identity, letter, case.readers, case.n):
            continue
        moves = key["T"].copy()
        moves[letter] = identity
        changed = encrypt(key["plaintext"], key["q"], moves, case.readers)
        bad = [i for i, (actual, expected) in enumerate(zip(changed, case.ciphertext, strict=True))
               if actual != expected]
        if bad:
            return dict(packet=local_pin(packet), exact_messages=9, exact_characters=1027,
                        legal_altered_row=letter, failed_messages=bad)
    raise AssertionError("No legal one-row mutation failed re-encryption")


def stage0():
    stage("STAGE0_START", status="RUNNING", stage_cap_seconds=1500)
    try:
        check_pins()
        builds = build_replay()
        historical = read(LANE1 / OPENED_GATE / "STAGE5_EN0.json")["derivation"]
        spec = read(LANE1 / OPENED_GATE / "COHORT.json")["plants"]["en0"]["packet"]
        packet = verify_local(dict(spec, path=str(LANE1 / spec["path"])))
        groups, witness = derive(parse(packet).ciphertext, "opened-1560-en0", 1560000,
                                 WORK / "stage0", stage0=True)
        from cr1558_rules import pairs

        assert witness["ciphertext_sha256"] == historical["ciphertext_sha256"]
        assert witness["ties"]["sha256"] == historical["ties"]["sha256"]
        assert witness["ties"]["bytes"] == historical["ties"]["bytes"]
        assert witness["pipeline"]["alternatives_sha256"] == historical["pipeline"]["alternatives_sha256"]
        assert len(pairs(groups)) == historical["pairs"]
        known = replay_control()
        assert elapsed() < 1500
    except Exception as error:
        stage("STAGE0", status="FAIL", error=repr(error))
        raise
    stage("STAGE0", status="PASS", pins=local_pin(PINS), builds=builds, opened_replay=witness,
          pairs=len(pairs(groups)), known_key=known)


if __name__ == "__main__":
    setup()
    if sys.argv[1:] and sys.argv[1] == "blind":
        blind_worker(Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4])
    else:
        stage0()
