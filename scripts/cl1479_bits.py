"""Finite bit-vector transport for an unresolved Stage 2 L1249 minimum."""
from collections import defaultdict
import json
from pathlib import Path
import sys

import z3

from cl1479_model import L1249, SHAPES, cycle_shape, emit, pattern
import cl1479_run as runner

SELF = Path(__file__).resolve()


class Ring:
    def __init__(self, n, glyphs, crib):
        self.n = n
        self.bits = n.bit_length()  # Include the n sentinel.
        self.glyphs = pattern(glyphs)
        self.solver = z3.SolverFor("QF_BV")
        self.crib = pattern(crib) if crib is not None else None
        if self.crib is not None:
            assert len(set(self.crib)) == 2
            self.letters = [z3.BoolVal(bool(a)) for a in self.crib]
        else:
            self.letters = [z3.BoolVal(False)] + [z3.Bool(f"a{t}")
                                for t in range(1,len(self.glyphs))]
        self.reader = self.slot("reader1")
        self.solver.add(self.reader != 0)
        self.rows = [self.move(a) for a in range(2)]
        self.trajectories()

    def value(self, x):
        return z3.BitVecVal(x,self.bits)

    def slot(self, name):
        x = z3.BitVec(name,self.bits)
        self.solver.add(z3.ULT(x,self.n))
        return x

    def move(self, a):
        sites = [z3.BitVec(f"s{a}_{i}",self.bits) for i in range(4)]
        kind = z3.BitVec(f"kind{a}",3)
        shapes = SHAPES[L1249]
        self.solver.add(z3.ULT(kind,len(shapes)))
        for j,(_,width) in enumerate(shapes):
            conditions = [z3.ULT(s,self.n) if i < width else s == self.n
                          for i,s in enumerate(sites)]
            conditions += [z3.ULT(sites[i-1],sites[i]) for i in range(1,width)]
            self.solver.add(z3.Implies(kind == j,z3.And(*conditions)))
        return sites, kind

    def phase(self, x, clock, padded=False):
        shift = clock%self.n
        rotated = z3.If(z3.UGE(x,shift),x-shift,x+self.n-shift)
        return z3.If(x == self.n,x,rotated) if padded else rotated

    def row_at(self, t):
        shifted = [[self.phase(x,t+1,True) for x in sites] for sites,_ in self.rows]
        targets = []
        for a,(_,kind) in enumerate(self.rows):
            shape = SHAPES[L1249]
            row = []
            for i in range(4):
                dest = shifted[a][shape[-1][0][i]]
                for j,(perm,_) in reversed(list(enumerate(shape[:-1]))):
                    dest = z3.If(kind == j,shifted[a][perm[i]],dest)
                row.append(dest)
            targets.append(row)
        return [[z3.If(self.letters[t],b,a) for a,b in zip(*rows,strict=True)]
                for rows in (shifted,targets)]

    def trajectories(self):
        seen = defaultdict(list)
        for t,g in enumerate(self.glyphs):
            seen[g].append(t)
        length = len(self.glyphs)
        self.anchor = min(range(length),key=lambda t:sum(
            max(t,v[-1])-min(t,v[0]) for v in seen.values()))
        rows = [self.row_at(t) for t in range(length-1)]
        by_time = [[] for _ in range(length)]
        self.traces = {}
        for g,times in seen.items():
            lo,hi = min(times[0],self.anchor),max(times[-1],self.anchor)
            trajectory = {t:self.slot(f"g{g}_{t}") for t in range(lo,hi+1)}
            self.traces[g] = trajectory
            for t,x in trajectory.items():
                by_time[t].append(x)
                if t in times:
                    target = z3.If(self.letters[t],self.phase(self.reader,t),
                                   self.value((-t)%self.n))
                    self.solver.add(x == target)
                if t < hi:
                    y = trajectory[t+1]
                    src,dst = rows[t]
                    step,undo = x,y
                    for i in reversed(range(4)):
                        step = z3.If(x==src[i],dst[i],step)
                        undo = z3.If(y==dst[i],src[i],undo)
                    self.solver.add(y == step,x == undo)
            for t,u in zip(times,times[1:]):
                if (u-t)%self.n:
                    self.solver.add(z3.Or(self.letters[t] != self.letters[u],
                        *(trajectory[k] != trajectory[k+1] for k in range(t,u))))
        for t,group in enumerate(by_time):
            if len(group)>1 and (t == self.anchor or t%4 == 0):
                self.solver.add(z3.Distinct(*group))

    def synthetic_replay(self):
        model = self.solver.model()
        vals = lambda row:[model.eval(x,model_completion=True).as_long() for x in row]
        r, = vals([self.reader])
        plain = [int(z3.is_true(model.eval(x,model_completion=True))) for x in self.letters]
        moves = []
        for sites,kind in self.rows:
            coords = vals(sites)
            k, = vals([kind])
            order,count = SHAPES[L1249][k]
            move = list(range(self.n))
            for i in range(count):
                move[coords[i]] = coords[order[i]]
            assert cycle_shape(move) in ((),(3,),(2,2))
            moves.append(move)
        deck = [-1]*self.n
        for g,trail in self.traces.items():
            site, = vals([trail[self.anchor]])
            pos = (site+self.anchor)%self.n
            assert deck[pos] == -1
            deck[pos] = g
        spare = iter(range(len(self.traces),self.n))
        deck = [g if g >= 0 else next(spare) for g in deck]
        for a in reversed(plain[:self.anchor]):
            deck = [deck[moves[a][(s+1)%self.n]] for s in range(self.n)]
        assert tuple(emit(plain,deck,[0,r],moves)) == self.glyphs


def child(data, cap):
    task = Ring(data["n"],data["glyphs"],data.get("crib"))
    task.solver.set(timeout=int(1000*cap),threads=1,random_seed=1479)
    status = task.solver.check()
    if status == z3.sat and data.get("synthetic"):
        task.synthetic_replay()
    return "SAT" if status == z3.sat else "UNSAT" if status == z3.unsat else "TIMEOUT"


def controls():
    runner.clock("stage2_bits_controls_before")
    old = runner.read(runner.OUT/"STAGE0.json")["cases"]
    jobs, expected = [], {}
    for i in range(8):
        for j in (0,2,3):
            name = f"toy_{i}_{j}_L1249"
            task = runner.read(runner.WORK/"jobs"/f"{name}.input.json")
            label = f"bits_{name}"
            jobs.append((label,dict(n=7,glyphs=task["copies"][0],
                                    crib=task["crib"],synthetic=True)))
            expected[label] = old[name]["expected"]
    for case in ("plant_en0","c0nd_fi0"):
        task = runner.read(runner.WORK/"jobs"/f"size_{case}_L1249_2_0.input.json")
        label = f"bits_{case}"
        jobs.append((label,dict(n=83,glyphs=task["copies"][0],synthetic=True)))
        expected[label] = "SAT"
    result = dict(runner.batch(jobs,job_cap=100,workers=1))
    assert all(result[k]["verdict"] == v for k,v in expected.items())
    runner.write(runner.OUT/"STAGE2_BITS_CONTROLS.json",dict(cases=result,expected=expected,
                 version=runner.pin(SELF),z3=z3.get_version_string()))
    runner.clock("stage2_bits_controls_after", checked=len(result))


def target():
    primary = runner.OUT/"STAGE2.json"
    review = runner.OUT/"STAGE2_BITS_CONTROLS.json"
    assert runner.read(review)["version"] == runner.pin(SELF)
    tasks = []
    for row in runner.read(primary)["cases"]:
        arm = row["arms"][L1249]
        if row["cohort"] != "S3" or arm["minimum"] is not None or arm["lower"] != 2:
            continue
        label = row["id"]
        data = runner.read(runner.WORK/"jobs"/f"size_{label}_L1249_2_0.input.json")
        tasks.append((f"bits_{label}",dict(n=83,glyphs=data["copies"][0],synthetic=False)))
    runner.clock("stage2_bits_before", count=len(tasks))
    rows = {label.removeprefix("bits_"):result
            for label,result in runner.batch(tasks,job_cap=540,workers=1)}
    runner.write(runner.OUT/"STAGE2_BITS.json",dict(rows=rows,letters_at_most=2,law=L1249,
                 original=runner.pin(primary),controls=runner.pin(review),version=runner.pin(SELF)))
    runner.clock("stage2_bits_after", results={k:v["verdict"] for k,v in rows.items()})


if __name__ == "__main__":
    runner.SCRIPT = SELF
    name = sys.argv[1]
    if name == "solve":
        print(json.dumps(dict(verdict=child(runner.read(Path(sys.argv[2])),
                                            float(sys.argv[3])))), flush=True)
    elif name == "controls":
        controls()
    elif name == "target":
        target()
