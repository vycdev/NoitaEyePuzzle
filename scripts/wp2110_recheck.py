"""Reconstruct a retained control formula and independently recheck its LRAT."""

from argparse import ArgumentParser
from pathlib import Path
import shutil
from unittest.mock import patch

from cp2106_engine import cpu
from cp2106_model import Formula
from ft1578_runtime import awake, environment, pin, read, verify
from wp2110_base import ARCHIVE, CONTROLS, LANE1, OUT, ROOT, WORK
from wp2110_engine import CHECKER, NoSolver, budget, run_child
from wp2110_model import CribTransport


def archived_case(name):
    archived = read(ARCHIVE / "PREREG.json")["archived_origins"][name]
    for location in (LANE1 / archived["path"], ARCHIVE / "generated/inputs" / f"{name}.json"):
        if location.is_file():
            verify(archived, location)
            return read(location)
    raise FileNotFoundError(archived["path"])


def recheck(name, width, cap=120, *, awake_cap=None):
    stop = cpu() + cap
    deadline = awake() + (awake_cap if awake_cap is not None else cap * 3)
    with patch("wp2110_engine.remaining", lambda: deadline - awake() + 180):
        return reconstruct(name, width, cap, stop, deadline)


def reconstruct(name, width, cap, stop, deadline):
    stage1 = read(OUT / "STAGE1.json")
    row, = [row for row in stage1["outcomes"][name] if row["width"] == width]
    assert row["status"] == "KEYLESS" and row["retained_trace"]
    archived = row["certificate"]
    proof = ROOT / archived["lrat"]["path"]
    verify(archived["lrat"], proof)
    verify(next(b for b in read(OUT / "PREREG.json")["builds"] if Path(b["path"]).name == "lrat-trim"), CHECKER)
    directory = WORK / "replay" / f"{name}-{width}"
    directory.mkdir(parents=True, exist_ok=True)
    cnf, log = directory / "formula.cnf", directory / "check.log"
    try:
        packet = dict(archived_case(name), width=width)
        with cnf.open("w", buffering=1 << 20) as stream:
            formula = Formula(NoSolver(), stream)
            model = CribTransport(packet, formula, lambda: budget(stop, deadline, "REPLAY_BUILD"))
            for index in row["extra_anchors"]:
                model.refine(index)
            formula.finish()
        verify(archived["cnf"], cnf)
        code, checker_cpu, _ = run_child([CHECKER, "--forward", cnf, proof], log, stop, deadline, "REPLAY_CHECK")
        assert code == 20 and "s VERIFIED" in log.read_text()
        return dict(status="PASS", sheet=name, width=width, cpu_s=round(cpu() - (stop - cap), 6),
                    checker_cpu_s=checker_cpu, cnf=archived["cnf"], proof=pin(proof))
    finally:
        shutil.rmtree(directory)


if __name__ == "__main__":
    args = ArgumentParser(description=__doc__)
    args.add_argument("sheet", choices=CONTROLS)
    args.add_argument("width", type=int)
    query = args.parse_args()
    environment(WORK / "tmp")
    print(recheck(query.sheet, query.width))
