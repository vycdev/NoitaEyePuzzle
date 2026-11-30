"""Clock-zero replay of the pinned word-reset exclusion and its SAT certificate."""

from collections import defaultdict
import json
from pathlib import Path
from time import process_time

from pysat.solvers import Solver

import fa2101_glyphs as glyphs
import fa2101_word_reset as reset
from cp2106_engine import archive_proof, check_certificate, cpu, guard
from cp2106_intake import OUT, ROOT, WORK, begin, checkpoint, remaining
from cp2106_model import Formula
from ft1578_runtime import environment, pin, read, write

FOUNDATION = ROOT / "results/foundation_2101_20261129"


def make_cnf(f, sheet, n, readers, max_word):
    """Derive per-glyph age profiles from one injective reset deck."""
    bank = f.row(n)
    f.add([bank[0]])
    f.count(bank, readers, exact=True)
    for p in range(n):
        f.add([-bank[p], -bank[(p + 1) % n]])
    labels = sorted({g for row in sheet.values() for g in row})
    offsets = {g: f.row(n) for g in labels}
    for row in offsets.values():
        f.one(row)
    for p in range(n):
        if len(labels) > 1:
            f.count([row[p] for row in offsets.values()], 1)
    read_age, place_age = {}, defaultdict(set)
    for row in sheet.values():
        for t, glyph in enumerate(row):
            place_age[glyph].update(range(min(t, max_word) + 1))
    for g, row in offsets.items():
        for age in sorted(place_age[g]):
            v = read_age[g, age] = f.new()
            for p, at_p in enumerate(row):
                site = bank[(p - age) % n]
                f.add([-at_p, -v, site])
                f.add([-at_p, v, -site])
    ages_by_body = {}
    for name, row in sheet.items():
        ages = ages_by_body[name] = [f.row(min(t, max_word) + 1) for t in range(len(row))]
        for t, g in enumerate(row):
            f.one(ages[t])
            for age, at_age in enumerate(ages[t]):
                is_space = offsets[g][age]
                f.add([-at_age, read_age[g, age]])
                if age == 0:
                    f.add([-at_age, -is_space])
                if age == max_word:
                    f.add([-at_age, is_space])
                if t + 1 < len(row):
                    f.add([-at_age, -is_space, ages[t + 1][0]])
                    if age < max_word:
                        f.add([-at_age, is_space, ages[t + 1][age + 1]])
    return bank, offsets, ages_by_body


def exact_sat(sheet, n, readers, word_limit, directory, cap):
    start = cpu()
    deadline = start + cap
    directory.mkdir(parents=True, exist_ok=True)
    cnf = directory / "formula.cnf"
    proof = directory / "refutation.drat"
    log = directory / "check.log"
    with Solver(name="cadical195", with_proof=True) as sat, cnf.open("w", buffering=1 << 20) as stream:
        f = Formula(sat, stream)
        bank, offsets, ages = make_cnf(f, sheet, n, readers, word_limit)
        f.finish()
        result = None
        while result is None:
            guard(deadline)
            sat.conf_budget(2048)
            result = sat.solve_limited()
        row = dict(cnf=pin(cnf), clauses=f.clauses, variables=f.variables,
                   solver_cpu_s=cpu() - start, stats=sat.accum_stats())
        if result:
            yes = set(v for v in sat.get_model() if v > 0)
            occupied = {p for p, v in enumerate(bank) if v in yes}
            locations = {g: next(p for p, v in enumerate(vs) if v in yes) for g, vs in offsets.items()}
            assert len(occupied) == readers and 0 in occupied
            assert all((p + 1) % n not in occupied for p in occupied)
            assert len(set(locations.values())) == len(locations)
            for name, line in sheet.items():
                age = 0
                for t, g in enumerate(line):
                    assert ages[name][t][age] in yes
                    site = (locations[g] - age) % n
                    assert site in occupied and (site != 0 or age > 0)
                    assert site == 0 or age < word_limit
                    age = 0 if site == 0 else age + 1
            witness = directory / "witness.json"
            write(witness, dict(bank=sorted(occupied), locations=locations))
            row.update(status="SAT", witness=pin(witness))
        else:
            archive_proof(sat, proof)
            row.update(status="UNSAT")
    if not result:
        row["certificate"] = check_certificate(cnf, proof, deadline, log)
    row["total_cpu_s"] = cpu() - start
    write(directory / "receipt.json", row)
    return row


def stage():
    environment(WORK / "tmp")
    assert read(OUT / "STAGE0A.json")["status"] == "PASS"
    begin("STAGE0B")
    # The only real-glyph access in this step. The test was specified before
    # opening the data: no dropped header, no model changes, bank 27, ages 0–12.
    pins = read(FOUNDATION / "GLYPHS.json")["inputs"]
    inputs = [pin(ROOT / name) for name in pins]
    assert all(item["sha256"] == pins[item["path"]] for item in inputs)
    sheet = glyphs.published_sheet()
    other = json.loads(glyphs.JSON_PATH.read_text())["messages"]
    assert all(sheet[name] == other[name]["values"] for name in glyphs.ORDER)
    start = process_time()
    fixtures = reset.synthetic_checks()
    cp = reset.feasibility(sheet, 83, 27, 12, min(880, remaining() - 120))
    cp_cpu = process_time() - start
    write(OUT / "RESET_FIXED.json", dict(status=cp["status"], committed_model=pin(Path(reset.__file__)),
          pinned_glyphs=inputs, cpu_s=cp_cpu, controls=fixtures, model=cp,
          clocks="raw first glyph inside each body at age zero", observations=sum(map(len, sheet.values()))))
    checked = {}
    work = WORK / "clock_zero"
    for key, row in fixtures.items():
        proof = exact_sat(row["bodies"], 9, 3, 2, work / key, 30)
        assert proof["status"] == ("SAT" if key == "satisfying" else "UNSAT")
        checked[key] = proof
    proof = exact_sat(sheet, 83, 27, 12, work / "full", min(1800, remaining() - 120))
    if cp["status"] != "UNKNOWN":
        assert (proof["status"] == "UNSAT") == (cp["status"] == "INFEASIBLE")
    checkpoint("STAGE0B", status="HOLDS" if proof["status"] == "UNSAT" else "FAILS",
               committed_solver_cpu_s=cp_cpu, published=proof, synthetic=checked,
               cpu_s=cp_cpu + proof["total_cpu_s"] + sum(x["total_cpu_s"] for x in checked.values()))


if __name__ == "__main__":
    stage()
