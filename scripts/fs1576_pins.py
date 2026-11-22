"""Copy only the named practice files, then certify the frozen English formula."""
from pathlib import Path
import shutil
import sys

from cl1466_engine import load_case
from fs1576_formula import build, checked_key, full_key_lits, grade, new_solver
from fs1576_runtime import OUT, PYTHON, WORK, checkpoint, children, setup
from sc1409_replay_io import pin, read, verify, write
from sc1409_replay_sat import FALSE

RD = Path("generated/rd1572")
MP = Path("generated/mp1575")
FALLBACK = Path.home() / "code/NoitaEyePuzzle-lane3/generated/dt1568"
RD_REF = Path("results/rowdom43_1572_20261121/STAGE0.json")
MP_REF = Path("results/movepin83_1575_20261121/STAGE0.json")
DT_REF = Path("results/decktext83_1568_20261121/STAGE1.json")


def copy(expected):
    source = Path(expected["path"])
    if not source.is_file() and source.is_relative_to(RD):
        source = FALLBACK / source.relative_to(RD)
    assert source.is_file(), source
    relative = source.relative_to(FALLBACK) if source.is_relative_to(FALLBACK) else Path(*source.parts[2:])
    target = WORK / relative
    assert not target.is_symlink()
    shutil.copyfile(source, target)
    return dict(verify(expected | {"path": str(target)}), source=str(source))


def prepare():
    checkpoint("STAGE0_START", status="RUNNING")
    rd, mp = read(RD_REF), read(MP_REF)
    copied = []
    for lang in ("en", "fi"):
        plant = rd["inputs"]["packets"][f"43-{lang}"]
        for spec in (plant["answer"], *plant["modes"]["full"].values()):
            copied.append(copy(spec))
    copied.extend(copy(spec) for spec in rd["inputs"]["assets"].values())
    for spec in mp["copied"]:
        path = Path(spec["path"])
        if path.name.startswith("83-en") or path.parent == MP / "frozen":
            copied.append(copy(spec))
    for suffix in (".json", ".root.json", ".prefix.txt"):
        copied.append(copy(pin(MP / "inputs" / f"43-en-null{suffix}")))
    reference = read(DT_REF)["formula_rows"]["43"]["full"]["cells"]["en"]["cnf"]
    assert reference["clauses"] == 5612333
    return copied, reference


def keyed(output):
    case = load_case(WORK / "inputs/43-en-full.json")
    answer = read(WORK / "answers/43-en.json")
    root = read(WORK / "inputs/43-en-full.root.json")
    with new_solver(False) as solver:
        model = build(solver, case, root)
        cnf = model.formula.counts()
        assert cnf["clauses"] == 5612333, cnf
        lits = full_key_lits(model, answer)
        assert FALSE not in lits and solver.solve(assumptions=lits)
        witness = checked_key(model, solver)
        assert witness == answer
        write(output, dict(status="SAT", cnf=cnf, grade=grade(case, witness),
                           assumptions=len(lits), solver=solver.accum_stats()))


def stage0():
    copied, reference = prepare()
    output = WORK / "runs/43-en-keyed.json"
    timing = children([("43-en-keyed", 4, 175, lambda _: [
        PYTHON, "-B", "scripts/fs1576_pins.py", "keyed", output])], 185)["43-en-keyed"]
    assert timing["returncode"] == 0 and not timing["watchdog"], timing
    result = read(output)
    assert result["status"] == "SAT" and result["cnf"] == reference
    checkpoint("STAGE0", status="PASS", copied=copied, reference=pin(DT_REF),
               formula=result, timing=timing, keyed_receipt=pin(output),
               historical_sources=[verify(spec) for spec in read(RD_REF)["frozen"]])


if __name__ == "__main__":
    setup()
    if sys.argv[1] == "keyed":
        keyed(sys.argv[2])
    else:
        try:
            stage0()
        except Exception as exc:
            checkpoint("STAGE0", status="FAIL_STOP", reason=str(exc))
            raise
