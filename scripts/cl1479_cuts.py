"""Stage 2 rotating-phase checker with implied repeated-substring constraints."""
import json
from pathlib import Path
import sys

from cl1479_model import L1249, pattern
from cl1479_phase import PhasePuzzle, cp_model
import cl1479_run as runner

SELF = Path(__file__).resolve()


def first_disagreement(glyphs, left, right):
    relabel, inverse = {}, {}
    for offset in range(len(glyphs)-right):
        a,b = glyphs[left+offset],glyphs[right+offset]
        if relabel.setdefault(a,b) != b or inverse.setdefault(b,a) != a:
            return offset+1
    return None


def add_copy_cuts(puzzle):
    different = {}
    glyphs = puzzle.glyphs
    # If two plaintext substrings are equal, the two starting charts differ
    # only by a fixed glyph naming throughout those common moves.
    for j in range(1,len(glyphs)):
        for i in range(j):
            width = first_disagreement(glyphs,i,j)
            if width is None:
                continue
            terms = []
            for a,b in zip(range(i,i+width),range(j,j+width)):
                if (a,b) not in different:
                    x = puzzle.model.new_bool_var(f"letters_differ_{a}_{b}")
                    puzzle.model.add(puzzle.plain[a] != puzzle.plain[b]).only_enforce_if(x)
                    puzzle.model.add(puzzle.plain[a] == puzzle.plain[b]).only_enforce_if(~x)
                    different[a,b] = x
                terms.append(different[a,b])
            puzzle.model.add_bool_or(terms)


def child(data, cap):
    glyphs = data["glyphs"]
    plain = pattern(data["crib"]) if "crib" in data else None
    puzzle = PhasePuzzle(glyphs,data["n"],L1249,plain,2)
    add_copy_cuts(puzzle)
    restrict = data.get("support")
    if restrict is not None:
        for row,width in zip(puzzle.moves,restrict,strict=True):
            for i,site in enumerate(row[:4]):
                if i < width:
                    puzzle.model.add(site < data["n"])
                else:
                    puzzle.model.add(site == data["n"])
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = cap
    solver.parameters.random_seed = data.get("seed",1479)
    if data.get("randomize"):
        solver.parameters.randomize_search = True
        solver.parameters.random_branches_ratio = 0.015
        solver.parameters.random_polarity_ratio = 0.015
    status = solver.solve(puzzle.model)
    if status == cp_model.MODEL_INVALID:
        raise ValueError(solver.solution_info())
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        if data.get("synthetic"):
            puzzle.check_replay(solver)
        return "SAT"
    if status == cp_model.INFEASIBLE:
        return "UNSAT" if restrict is None else "SUBSET_UNSAT"
    return "TIMEOUT"


def controls():
    runner.clock("stage2_cuts_controls_before")
    old = runner.read(runner.OUT/"STAGE0.json")["cases"]
    jobs, expected = [], {}
    for i in range(6):
        for j in (0,2,3):
            name = f"toy_{i}_{j}_L1249"
            payload = runner.read(runner.WORK/"jobs"/f"{name}.input.json")
            label = f"cuts_{name}"
            jobs.append((label,dict(n=7,glyphs=payload["copies"][0],
                                 crib=payload["crib"],synthetic=True)))
            expected[label] = old[name]["expected"]
    for case in ("plant_en2","plant_fi2","c0nd_fi1"):
        payload = runner.read(runner.WORK/"jobs"/f"size_{case}_L1249_2_0.input.json")
        label = f"cuts_{case}"
        jobs.append((label,dict(n=83,glyphs=payload["copies"][0],synthetic=True)))
        expected[label] = "SAT"
    outcomes = dict(runner.batch(jobs,job_cap=45,workers=1))
    assert all(outcomes[l]["verdict"] == v for l,v in expected.items())
    runner.write(runner.OUT/"STAGE2_CUTS_CONTROLS.json",dict(cases=outcomes,expected=expected,
                 version=runner.pin(SELF)))
    runner.clock("stage2_cuts_controls_after", checked=len(outcomes))


def target(mode):
    check = runner.OUT/"STAGE2_CUTS_CONTROLS.json"
    title = f"STAGE2_CUTS_{mode.upper()}.json"
    assert runner.read(check)["version"] == runner.pin(SELF)
    baseline = runner.OUT/"STAGE2.json"
    profile = dict(mode=mode)
    if mode == "exact":
        cap = 540
    elif mode == "random":
        profile.update(randomize=True,seed=147909)
        cap = 540
    else:
        assert len(mode) == 2 and set(mode) <= set("034")
        support = list(map(int,mode))
        profile.update(support=support,randomize=False,seed=1479)
        cap = 440
    jobs = []
    for row in runner.read(baseline)["cases"]:
        arm = row["arms"][L1249]
        if row["cohort"] != "S3" or arm["minimum"] is not None or arm["lower"] != 2:
            continue
        name = row["id"]
        payload = runner.read(runner.WORK/"jobs"/f"size_{name}_L1249_2_0.input.json")
        jobs.append((f"cuts_{mode}_{name}",dict(n=83,glyphs=payload["copies"][0],
                                               synthetic=False,**profile)))
    runner.clock("stage2_cuts_before",mode=mode,child_cap=cap,count=len(jobs))
    outcomes = {name.removeprefix(f"cuts_{mode}_"):result
                for name,result in runner.batch(jobs,job_cap=cap,workers=1)}
    runner.write(runner.OUT/title,dict(cases=outcomes,profile=profile,
                 original=runner.pin(baseline),controls=runner.pin(check),version=runner.pin(SELF)))
    runner.clock("stage2_cuts_after",mode=mode,results={k:v["verdict"] for k,v in outcomes.items()})


if __name__ == "__main__":
    runner.SCRIPT = SELF
    stage = sys.argv[1]
    if stage == "solve":
        print(json.dumps(dict(verdict=child(runner.read(Path(sys.argv[2])),float(sys.argv[3])))),
              flush=True)
    elif stage == "controls":
        controls()
    else:
        target(stage)
