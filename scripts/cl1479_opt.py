"""Check the final Stage 2 minimum by maximizing satisfied repeated emissions."""
from collections import defaultdict
import json
from pathlib import Path
import sys

from cl1479_model import L1249, pattern
from cl1479_phase import PhasePuzzle, cp_model
import cl1479_run as runner

SELF = Path(__file__).resolve()


class Emissions(PhasePuzzle):
    def build_trajectories(self):
        seen = defaultdict(list)
        for t,g in enumerate(self.glyphs):
            seen[g].append(t)
        anchor = min(range(self.length),key=lambda t:sum(
            max(t,ts[-1])-min(t,ts[0]) for ts in seen.values()))
        clocks = []
        for t in range(self.length):
            reader,row = self.at_clock(t)
            clocks.append((self.phase(reader,t,f"reader{t}"),
                           [self.phase(site,t+1,f"site{t}_{i}",padded=True)
                            for i,site in enumerate(row)] if t < self.length-1 else []))
        by_time, touches = [[] for _ in clocks], [[] for _ in clocks]
        self.traces = {}
        matched = []
        for g,times in seen.items():
            lo,hi = min(times[0],anchor),max(times[-1],anchor)
            trace = {t:self.slot(f"x{g}_{t}") for t in range(lo,hi+1)}
            self.traces[g] = trace
            for t,x in trace.items():
                by_time[t].append(x)
                if t == times[0]:
                    self.model.add(x == clocks[t][0])
                elif t in times[1:]:
                    good = self.model.new_bool_var(f"repeat{t}")
                    self.model.add(x == clocks[t][0]).only_enforce_if(good)
                    matched.append(good)
                if t == hi:
                    continue
                y = trace[t+1]
                row = clocks[t][1]
                hits = []
                for i in range(4):
                    hit = self.model.new_bool_var(f"hit{g}_{t}_{i}")
                    self.model.add(x == row[i]).only_enforce_if(hit)
                    self.model.add(x != row[i]).only_enforce_if(~hit)
                    self.model.add(y == row[i+4]).only_enforce_if(hit)
                    self.model.add(x != y).only_enforce_if(hit)
                    hits.append(hit)
                touches[t].extend(hits)
                self.model.add(y == x).only_enforce_if([~h for h in hits])
        for positions, changed in zip(by_time,touches,strict=True):
            if len(positions) > 1:
                self.model.add_all_different(positions)
            if len(changed) > 4:
                self.model.add(sum(changed) <= 4)
        self.goal = len(matched)
        self.model.maximize(sum(matched))


class CheckObjective(cp_model.CpSolverSolutionCallback):
    def __init__(self, target):
        super().__init__()
        self.target = target

    def on_solution_callback(self):
        if self.objective_value >= self.target:
            self.stop_search()


def solve(data, cap):
    crib = pattern(data["crib"]) if "crib" in data else None
    model = Emissions(data["glyphs"],data["n"],L1249,crib,2)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = cap
    solver.parameters.random_seed = 1479
    status = solver.solve(model.model,CheckObjective(model.goal))
    if status == cp_model.MODEL_INVALID:
        raise ValueError(solver.solution_info())
    if status in (cp_model.FEASIBLE,cp_model.OPTIMAL) and solver.objective_value >= model.goal:
        if data.get("synthetic"):
            model.check_replay(solver)
        return "SAT"
    if status in (cp_model.OPTIMAL,cp_model.INFEASIBLE):
        return "UNSAT"
    return "TIMEOUT"


def controls():
    runner.clock("stage2_opt_controls_before")
    original = runner.read(runner.OUT/"STAGE0.json")["cases"]
    jobs, expect = [], {}
    for i in range(5):
        for j in (0,2,3):
            label = f"toy_{i}_{j}_L1249"
            data = runner.read(runner.WORK/"jobs"/f"{label}.input.json")
            name = f"opt_{label}"
            jobs.append((name,dict(glyphs=data["copies"][0],n=7,crib=data["crib"],synthetic=True)))
            expect[name] = original[label]["expected"]
    for case in ("plant_en0","plant_en2"):
        data = runner.read(runner.WORK/"jobs"/f"size_{case}_L1249_2_0.input.json")
        name = f"opt_{case}"
        jobs.append((name,dict(glyphs=data["copies"][0],n=83,synthetic=True)))
        expect[name] = "SAT"
    result = dict(runner.batch(jobs,job_cap=85,workers=1))
    assert all(result[name]["verdict"] == v for name,v in expect.items())
    runner.write(runner.OUT/"STAGE2_OPT_CONTROLS.json",dict(cases=result,expected=expect,
                 version=runner.pin(SELF)))
    runner.clock("stage2_opt_controls_after", checked=len(result))


def target():
    prior = runner.OUT/"STAGE2.json"
    review = runner.OUT/"STAGE2_OPT_CONTROLS.json"
    assert runner.read(review)["version"] == runner.pin(SELF)
    jobs = []
    for row in runner.read(prior)["cases"]:
        arm = row["arms"][L1249]
        if row["cohort"] == "S3" and arm["minimum"] is None and arm["lower"] == 2:
            name = row["id"]
            data = runner.read(runner.WORK/"jobs"/f"size_{name}_L1249_2_0.input.json")
            jobs.append((f"opt_{name}",dict(n=83,glyphs=data["copies"][0],synthetic=False)))
    runner.clock("stage2_opt_before", count=len(jobs), cap=600)
    outcomes = {name.removeprefix("opt_"):result for name,result in
                runner.batch(jobs,job_cap=600,workers=1)}
    runner.write(runner.OUT/"STAGE2_OPT.json",dict(cases=outcomes,original=runner.pin(prior),
                 controls=runner.pin(review),version=runner.pin(SELF)))
    runner.clock("stage2_opt_after", results={k:v["verdict"] for k,v in outcomes.items()})


if __name__ == "__main__":
    runner.SCRIPT = SELF
    stage = sys.argv[1]
    if stage == "solve":
        print(json.dumps(dict(verdict=solve(runner.read(Path(sys.argv[2])),float(sys.argv[3])))),
              flush=True)
    elif stage == "controls":
        controls()
    elif stage == "target":
        target()
