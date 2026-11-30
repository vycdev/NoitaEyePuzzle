"""Reconstruct a certified CNF or replay a retained pc2106-v1 DRAT proof."""

import argparse
import gzip
from pathlib import Path
import shutil

from cp2106_engine import build_checker, check_certificate, cpu
from cp2106_intake import OUT, ROOT, WORK
from cp2106_model import Formula, Transport
from ft1578_runtime import environment, pin, read


class NoSolver:
    def add_clause(self, clause):
        pass


def compact(directory, certificate):
    proof = directory / "refutation.drat"
    raw = certificate["drat"]
    assert pin(proof) == raw
    with proof.open("rb") as source, gzip.open(directory / "refutation.drat.gz", "wb", compresslevel=1) as stream:
        shutil.copyfileobj(source, stream, 1 << 20)
    proof.unlink()
    (directory / "formula.cnf").unlink()


def recheck(packet, receipt, directory, *, reset=False, cap=600):
    cnf = directory / "replay.cnf"
    proof = directory / "replay.drat"
    result = receipt["certificate"]
    try:
        with cnf.open("w", buffering=1 << 20) as stream:
            f = Formula(NoSolver(), stream)
            if reset:
                from cp2106_reset import make_cnf
                make_cnf(f, packet, 83, 27, 12)
            else:
                machine = Transport(dict(packet, width=receipt["width"]), f, lambda: None)
                for i in receipt["refinement_anchors"]:
                    machine.refine(i)
            f.finish()
        packed = directory / "refutation.drat.gz"
        if packed.exists():
            with gzip.open(packed, "rb") as source, proof.open("wb") as dest:
                shutil.copyfileobj(source, dest, 1 << 20)
        else:
            shutil.copyfile(directory / "refutation.drat", proof)
        for file, label in ((cnf, "cnf"), (proof, "drat")):
            record = pin(file)
            assert all(record[k] == result[label][k] for k in ("bytes", "sha256"))
        replay = check_certificate(cnf, proof, cpu() + cap, directory / "recheck.log")
        return replay
    finally:
        cnf.unlink(missing_ok=True)
        proof.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sheet")
    parser.add_argument("width", type=int, nargs="?")
    args = parser.parse_args()
    environment(WORK / "tmp")
    build_checker()
    if args.sheet == "clock-zero":
        from fa2101_glyphs import published_sheet
        from cp2106_reset import FOUNDATION

        expected = read(FOUNDATION / "GLYPHS.json")["inputs"]
        assert all(pin(ROOT / path)["sha256"] == sha for path, sha in expected.items())
        target = WORK / "clock_zero/full"
        print(recheck(published_sheet(), read(target / "receipt.json"), target, reset=True))
    else:
        target = WORK / "sheets" / args.sheet / str(args.width)
        packet = read(WORK / "inputs" / f"{args.sheet}.json")
        print(recheck(packet, read(target / "receipt.json"), target))


if __name__ == "__main__":
    main()
