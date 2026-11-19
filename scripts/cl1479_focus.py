"""Branch on repeated-emission letters before the remaining L1249 window slots."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

from cl1479_cuts import add_copy_cuts
from cl1479_model import L1249
from cl1479_phase import PhasePuzzle, cp_model
import cl1479_run as runner

SELF = Path(__file__).resolve()
PROFILES = ("focus", "alternating", "four_four", "first_readers", "full_moves")


def solve(payload, cap):
    n = payload["n"]
    p = PhasePuzzle(payload["glyphs"], n, L1249, None, 2)
    add_copy_cuts(p)
    repeats = defaultdict(list)
    for t,g in enumerate(p.glyphs):
        repeats[g].append(t)
    groups = [times for times in repeats.values() if len(times) > 1]
    order = []
    for times in sorted(groups,key=lambda ts:(-len(ts),-(ts[-1]-ts[0]))):
        order.extend([times[0],times[-1],*times[1:-1]])

    profile = payload["profile"]
    restricted = profile != "focus" or "distance" in payload
    if "distance" in payload:
        p.model.add(p.readers[1] == payload["distance"])
    if profile == "alternating":
        for times in groups:
            for t,u in zip(times,times[1:]):
                p.model.add(p.plain[t] != p.plain[u])
    elif profile == "four_four":
        for row in p.moves:
            p.model.add(row[3] < n)
    elif profile == "first_readers":
        for times in groups:
            p.model.add(p.plain[times[0]] == 0)
    elif profile == "full_moves":
        for row in p.moves:
            p.model.add(row[2] < n)

    options = [p.plain[t] for t in order if t > 0]
    if options:
        p.model.add_decision_strategy(options,cp_model.CHOOSE_FIRST,cp_model.SELECT_MIN_VALUE)
    for times in groups:
        for i,t in enumerate(times):
            if t > 0:
                p.model.add_hint(p.plain[t],i%2)

    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = cap
    solver.parameters.search_branching = cp_model.PARTIAL_FIXED_SEARCH
    solver.parameters.random_seed = 147944
    status = solver.solve(p.model)
    if status == cp_model.MODEL_INVALID:
        raise ValueError(solver.solution_info())
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        if payload["synthetic"]:
            p.check_replay(solver)
        return "SAT"
    if status == cp_model.INFEASIBLE:
        return "SUBSET_UNSAT" if restricted else "UNSAT"
    return "TIMEOUT"


def check():
    runner.clock("stage2_focus_controls_before")
    cases = ("plant_en0","plant_en1","plant_fi0","c0nd_en1","c0nd_fi0","c0nd_fi1")
    jobs = []
    for case in cases:
        d = runner.read(runner.WORK/"jobs"/f"size_{case}_L1249_2_0.input.json")
        jobs.append((f"focus_control_{case}",dict(glyphs=d["copies"][0], n=83,
                      profile="focus",synthetic=True)))
    outcomes = dict(runner.batch(jobs,job_cap=65,workers=1))
    verified = sum(z["verdict"] == "SAT" for z in outcomes.values())
    assert verified >= 4 and all(z["verdict"] in ("SAT","TIMEOUT") for z in outcomes.values())
    runner.write(runner.OUT/"STAGE2_FOCUS_CONTROLS.json",dict(cases=outcomes,version=runner.pin(SELF),
                 replay_passes=verified, all_synthetic_expected="SAT"))
    runner.clock("stage2_focus_controls_after", checked=len(outcomes), replay_passes=verified)


def target(profiles):
    control = runner.OUT/"STAGE2_FOCUS_CONTROLS.json"
    baseline = runner.OUT/"STAGE2.json"
    assert runner.read(control)["version"] == runner.pin(SELF)
    assert set(profiles) <= set(PROFILES)
    rows = [row for row in runner.read(baseline)["cases"] if row["cohort"] == "S3"
            and row["arms"][L1249]["minimum"] is None and row["arms"][L1249]["lower"] == 2]
    jobs = []
    for profile in profiles:
        for row in rows:
            label = row["id"]
            d = runner.read(runner.WORK/"jobs"/f"size_{label}_L1249_2_0.input.json")
            jobs.append((f"focus_{profile}_{label}",dict(glyphs=d["copies"][0], n=d["n"],
                         profile=profile,synthetic=False)))
    runner.clock("stage2_focus_before",profiles=profiles,checks=len(jobs))
    out = {}
    for label,result in runner.batch(jobs,job_cap=540,workers=1):
        out[label] = result
        runner.write(runner.OUT/"STAGE2_FOCUS.json",dict(cases=out,controls=runner.pin(control),
                     original=runner.pin(baseline),version=runner.pin(SELF)))
        if result["verdict"] in ("SAT","UNSAT"):
            break
    runner.clock("stage2_focus_after",results={k:v["verdict"] for k,v in out.items()})


def distances():
    control = runner.OUT/"STAGE2_FOCUS_CONTROLS.json"
    baseline = runner.OUT/"STAGE2.json"
    assert runner.read(control)["version"] == runner.pin(SELF)
    cases = [r for r in runner.read(baseline)["cases"] if r["cohort"] == "S3"
             and r["arms"][L1249]["minimum"] is None and r["arms"][L1249]["lower"] == 2]
    assert len(cases) == 1
    label = cases[0]["id"]
    data = runner.read(runner.WORK/"jobs"/f"size_{label}_L1249_2_0.input.json")
    n, glyphs = data["n"], data["copies"][0]
    gaps = Counter(t-u for t,g in enumerate(glyphs) for u in range(t) if g == glyphs[u])
    ordered = sorted(range(1,n),key=lambda d:(-gaps[d]-gaps[n-d],min(d,n-d),d))
    runner.clock("stage2_distances_before", count=len(ordered), cap=90)
    jobs = [(f"distance_{d}",dict(glyphs=glyphs,n=n,profile="focus",distance=d,
                                  synthetic=False)) for d in ordered]
    out = {}
    found = False
    stream = runner.batch(jobs,job_cap=90,workers=2)
    try:
        for name,result in stream:
            out[int(name.rsplit("_",1)[1])] = result
            found = result["verdict"] == "SAT"
            runner.write(runner.OUT/"STAGE2_DISTANCES.json",dict(case=label,ordered=ordered,
                         cases=out,controls=runner.pin(control),original=runner.pin(baseline),
                         version=runner.pin(SELF),
                         verdict="SAT" if found else "UNSAT" if len(out) == len(ordered) and
                                 all(row["verdict"] == "SUBSET_UNSAT" for row in out.values())
                                 else "TIMEOUT"))
            if found:
                break
    finally:
        stream.close()
    runner.clock("stage2_distances_after", tried=len(out), sat=found)


if __name__ == "__main__":
    runner.SCRIPT = SELF
    stage = sys.argv[1]
    if stage == "solve":
        print(json.dumps(dict(verdict=solve(runner.read(Path(sys.argv[2])),float(sys.argv[3])))),
              flush=True)
    elif stage == "controls":
        check()
    elif stage == "distances":
        distances()
    else:
        target(sys.argv[1:])
