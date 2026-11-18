"""Count the exact direct CNF without retaining it in a SAT solver."""
from pathlib import Path
import sys

from sm1408_io import OUT, WORK, parse, pin, read, write
from sm1408_run import PYTHON, awake, begin, checkpoint, run
from sm1408_sat import Formula, direct, key_variables


class CountOnly:
    def add_clause(self, clause):
        pass


def count(input_path, root_path, output_path):
    case = parse(input_path)
    root = read(root_path)
    assert root["status"] == "ROOT_COMPLETE"
    domains = root["root_domains"]
    formula = Formula(CountOnly())
    names, moves = key_variables(formula, case, domains)
    topology = direct(formula, case, domains, names, moves)
    write(output_path, dict(formula=formula.counts(), topology=topology))


def measure():
    deadline = begin(5)
    status = read(OUT / "RUN_pilot_en9_A.json")["status"]
    assert status == "WATCHDOG_MEMORY"
    folder = WORK / "runs"
    source = folder / "pilot_en9_A.txt"
    root = folder / "pilot_en9_A.root-export.json"
    destination = folder / "pilot_en9_A.count.json"
    timing = run("pilot_en9_A_count", [PYTHON, "-B", Path(__file__), source, root, destination],
                 300, deadline)
    result = read(destination) if destination.exists() else {}
    checkpoint("DIRECT_SIZE", status="COUNTED" if result else "CAPPED", timing=timing,
               artifact=pin(destination) if result else None, **result)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        measure()
    else:
        count(*sys.argv[1:])
