"""Run predeclared native fixture cells and replay the resulting witnesses literally."""

from argparse import ArgumentParser
import itertools
from pathlib import Path
import resource
import subprocess
import time

from catalog import BULK, OUT, physical_bodies, read_json, tiny_packet, write_json
from replay import csv_bodies, spread_at_prefixes, verify_witness


def make_witness(bodies, strict, exceptional):
    rows = []
    for lead, groups in ((1, strict), (2, exceptional)):
        for group in groups:
            possible = tuple(vector for vector in itertools.product(range(lead + 1), repeat=len(group))
                             if min(vector) == 0)
            starts = [next(vector for vector in possible
                           if spread_at_prefixes(body, group, vector) <= lead)
                      for body in bodies]
            rows.append((group, lead, starts))
    return rows


def qualify(binary, utc):
    start = time.process_time()
    tiny = read_json(BULK / "tiny.json")
    rows = []
    for index, cell in enumerate(tiny["fixtures"]):
        receipt = BULK / (Path(cell["file"]).stem + ".json")
        subprocess.run([binary, BULK / cell["file"], "2", receipt, utc], check=True)
        result = read_json(receipt)
        assert result["status"] == ("SAT" if cell["oracle_fit"] else "UNSAT"), (cell, result)
        if cell["oracle_fit"]:
            n, bodies = tiny_packet(257000 + index // 3, cell["sizes"], cell["mode"])
            assert n == cell["n"]
            strict, exceptional = result["strict_bags"], result["exceptional_bags"]
            assert len(strict) == 2 and sorted(map(len, exceptional)) == cell["sizes"]
            witness = make_witness(bodies, strict, exceptional)
            verified = verify_witness(bodies, witness, n, 5, 3, 5)
            assert verified["exceptions"] == 3
        rows.append({**cell, **result})
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    output = {"utc": utc, "fixtures": rows, "children_cpu": children.ru_utime + children.ru_stime,
              "replay_cpu": time.process_time() - start}
    write_json(OUT / "qualification.json", output)


def verify_eye(result_path, utc):
    start = time.process_time()
    result = read_json(result_path)
    assert result["status"] == "SAT"
    physical, csv = physical_bodies(), csv_bodies()
    assert physical == csv
    strict = result["strict_bags"]
    exceptional = result["exceptional_bags"]
    assert len(strict) == 24 and sorted(map(len, exceptional)) == [4, 5, 5]
    physical_witness = make_witness(physical, strict, exceptional)
    csv_witness = make_witness(csv, strict, exceptional)
    assert physical_witness == csv_witness
    first = verify_witness(physical, csv_witness, 83, 27, 3, 5)
    second = verify_witness(csv, physical_witness, 83, 27, 3, 5)
    assert first["exceptions"] == second["exceptions"] == 3
    write_json(OUT / "eye_witness.json",
               {"utc": utc, "physical": first, "csv": second, "witness": physical_witness,
                "cpu_seconds": time.process_time() - start})


def main():
    parser = ArgumentParser()
    parser.add_argument("stage", choices=("tiny", "witness"))
    parser.add_argument("path", type=Path)
    parser.add_argument("--utc", required=True)
    args = parser.parse_args()
    if args.stage == "tiny":
        qualify(args.path.resolve(), args.utc)
    else:
        verify_eye(args.path, args.utc)


if __name__ == "__main__":
    main()
