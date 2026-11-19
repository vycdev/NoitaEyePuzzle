"""Exact absolute-slot L1249 functions for the remaining Stage 2 bound."""
from collections import defaultdict
import json
from pathlib import Path
import sys

import z3

from cl1479_bits import Ring
from cl1479_model import L1249, SHAPES
from cl1479_uf import whole_deck
import cl1479_run as runner

SELF = Path(__file__).resolve()


class FixedActions(Ring):
    def trajectories(self):
        setup = self.solver.assertions()
        self.solver = z3.SolverFor("QF_UFBV")
        self.solver.add(*setup)
        sort = z3.BitVecSort(self.bits)
        self.forward = [z3.Function(f"forward_{i}",sort,sort) for i in range(2)]
        inverse = [z3.Function(f"backward_{i}",sort,sort) for i in range(2)]
        for a,(sites,kind) in enumerate(self.rows):
            order = SHAPES[L1249]
            dest = []
            for i in range(4):
                value = sites[order[-1][0][i]]
                for j,(perm,_) in reversed(list(enumerate(order[:-1]))):
                    value = z3.If(kind == j,sites[perm[i]],value)
                dest.append(value)
            for k in range(self.n):
                q = self.value((k+1)%self.n)
                target = q
                for i in reversed(range(4)):
                    target = z3.If(q == sites[i],dest[i],target)
                image = self.forward[a](self.value(k))
                self.solver.add(image == target,inverse[a](image) == self.value(k))

        seen = defaultdict(list)
        for t,g in enumerate(self.glyphs):
            seen[g].append(t)
        self.anchor = min(range(len(self.glyphs)),key=lambda t:sum(
            max(t,v[-1])-min(t,v[0]) for v in seen.values()))
        self.traces = {}
        for g,times in seen.items():
            lo,hi = min(self.anchor,times[0]),max(self.anchor,times[-1])
            trail = {t:self.slot(f"g{g}_{t}") for t in range(lo,hi+1)}
            self.traces[g] = trail
            for t in times:
                self.solver.add(trail[t] == z3.If(self.letters[t],self.reader,self.value(0)))
            for t in range(lo,hi):
                x,y = trail[t],trail[t+1]
                b = self.letters[t]
                self.solver.add(y == z3.If(b,self.forward[1](x),self.forward[0](x)),
                                x == z3.If(b,inverse[1](y),inverse[0](y)))
        if len(self.traces)>1:
            self.solver.add(z3.Distinct(*[p[self.anchor] for p in self.traces.values()]))

    def synthetic_replay(self):
        model = self.solver.model()
        moves = [[model.eval(row(self.value(i)),model_completion=True).as_long()
                  for i in range(self.n)] for row in self.forward]
        for a,row in enumerate(moves):
            assert sorted(row) == list(range(self.n))
            _,kind = self.rows[a]
            width = SHAPES[L1249][model.eval(kind,model_completion=True).as_long()][1]
            assert sum(row[(s-1)%self.n]!=s for s in range(self.n)) == width
        plain = [int(z3.is_true(model.eval(x,model_completion=True))) for x in self.letters]
        reader = model.eval(self.reader,model_completion=True).as_long()
        deck = [-1]*self.n
        for g,trace in self.traces.items():
            seat = model.eval(trace[self.anchor],model_completion=True).as_long()
            assert deck[seat] == -1
            deck[seat] = g
        spare = iter(range(len(self.traces),self.n))
        deck = [g if g >= 0 else next(spare) for g in deck]
        for a in reversed(plain[:self.anchor]):
            deck = [deck[moves[a][s]] for s in range(self.n)]
        assert whole_deck(plain,deck,moves,(0,reader)) == self.glyphs


def solve(data, cap):
    test = FixedActions(data["n"],data["glyphs"],data.get("crib"))
    test.solver.set(timeout=int(1000*cap),threads=1,random_seed=1479)
    status = test.solver.check()
    if status == z3.sat and data.get("synthetic"):
        test.synthetic_replay()
    return "SAT" if status == z3.sat else "UNSAT" if status == z3.unsat else "TIMEOUT"


def controls():
    runner.clock("stage2_ring_uf_controls_before")
    previous = runner.read(runner.OUT/"STAGE0.json")["cases"]
    jobs,expected = [],{}
    for i in range(6):
        for j in (0,2,3):
            name = f"toy_{i}_{j}_L1249"
            p = runner.read(runner.WORK/"jobs"/f"{name}.input.json")
            label = f"ring_uf_{name}"
            jobs.append((label,dict(n=7,glyphs=p["copies"][0],crib=p["crib"],synthetic=True)))
            expected[label] = previous[name]["expected"]
    for case in ("plant_en0","plant_en2"):
        p = runner.read(runner.WORK/"jobs"/f"size_{case}_L1249_2_0.input.json")
        label = f"ring_uf_{case}"
        jobs.append((label,dict(n=83,glyphs=p["copies"][0],synthetic=True)))
        expected[label] = "SAT"
    actual = dict(runner.batch(jobs,job_cap=75,workers=1))
    assert all(actual[k]["verdict"] == v for k,v in expected.items())
    runner.write(runner.OUT/"STAGE2_RING_UF_CONTROLS.json",dict(cases=actual,
                 expected=expected,version=runner.pin(SELF)))
    runner.clock("stage2_ring_uf_controls_after", checked=len(actual))


def target():
    prior = runner.OUT/"STAGE2.json"
    audit = runner.OUT/"STAGE2_RING_UF_CONTROLS.json"
    assert runner.read(audit)["version"] == runner.pin(SELF)
    jobs = []
    for row in runner.read(prior)["cases"]:
        arm = row["arms"][L1249]
        if row["cohort"] == "S3" and arm["minimum"] is None and arm["lower"] == 2:
            label = row["id"]
            data = runner.read(runner.WORK/"jobs"/f"size_{label}_L1249_2_0.input.json")
            jobs.append((f"ring_uf_{label}",dict(n=83,glyphs=data["copies"][0],synthetic=False)))
    runner.clock("stage2_ring_uf_before", cases=len(jobs), cap=600)
    results = {name.removeprefix("ring_uf_"):value
               for name,value in runner.batch(jobs,job_cap=600,workers=1)}
    runner.write(runner.OUT/"STAGE2_RING_UF.json",dict(cases=results,original=runner.pin(prior),
                 controls=runner.pin(audit),version=runner.pin(SELF)))
    runner.clock("stage2_ring_uf_after", results={k:v["verdict"] for k,v in results.items()})


if __name__ == "__main__":
    runner.SCRIPT = SELF
    action = sys.argv[1]
    if action == "solve":
        print(json.dumps(dict(verdict=solve(runner.read(Path(sys.argv[2])),float(sys.argv[3])))),
              flush=True)
    elif action == "controls":
        controls()
    elif action == "target":
        target()
