"""Equivalent rotating coordinates for unresolved Stage 2 minima only."""
from collections import defaultdict
import json
from pathlib import Path
import sys

from cl1479_model import FREE, L1249, Puzzle, cp_model, cycle_shape, emit, pattern
import cl1479_run as runner

SELF = Path(__file__).resolve()
TIME = 360


class PhasePuzzle(Puzzle):
    """The physical slot s at clock t is stored as (s-t) modulo the deck size."""

    def phase(self, slot, t, name, padded=False):
        n = self.n
        shift = t % n
        if shift == 0:
            return slot
        result = self.integer(0, n if padded else n-1, f"phase_{name}")
        wrap = self.model.new_bool_var(f"phase_wrap_{name}")
        if padded:
            pad = self.model.new_bool_var(f"phase_pad_{name}")
            self.model.add(slot == n).only_enforce_if(pad)
            self.model.add(slot < n).only_enforce_if(~pad)
            self.model.add(result == n).only_enforce_if(pad)
            self.model.add(result < n).only_enforce_if(~pad)
            self.model.add(result == slot-shift+n*wrap).only_enforce_if(~pad)
        else:
            self.model.add(result == slot-shift+n*wrap)
        return result

    def build_trajectories(self):
        appearances = defaultdict(list)
        for t, g in enumerate(self.glyphs):
            appearances[g].append(t)
        anchor = min(range(self.length), key=lambda ref: sum(
            max(times[-1], ref) - min(times[0], ref) for times in appearances.values()))
        clocks = []
        for t in range(self.length):
            reader, row = self.at_clock(t)
            clocks.append((self.phase(reader, t, f"reader{t}"),
                           [self.phase(s, t+1, f"site{t}_{i}", padded=True)
                            for i,s in enumerate(row)] if t < self.length-1 else []))
        by_time, touches = [[] for _ in clocks], [[] for _ in clocks]
        self.traces = {}
        for glyph, times in appearances.items():
            lo, hi = min(times[0],anchor), max(times[-1],anchor)
            slots = {t:self.slot(f"x{glyph}_{t}") for t in range(lo,hi+1)}
            self.traces[glyph] = slots
            hits = {}
            for t, before in slots.items():
                by_time[t].append(before)
                if t in times:
                    self.model.add(before == clocks[t][0])
                if t == hi:
                    continue
                after = slots[t+1]
                row = clocks[t][1]
                hits[t] = []
                for i in range(4):
                    hit = self.model.new_bool_var(f"hit{glyph}_{t}_{i}")
                    hits[t].append(hit)
                    self.model.add(before == row[i]).only_enforce_if(hit)
                    self.model.add(before != row[i]).only_enforce_if(~hit)
                    self.model.add(after == row[i+4]).only_enforce_if(hit)
                    self.model.add(after != before).only_enforce_if(hit)
                self.model.add(before == after).only_enforce_if([~h for h in hits[t]])
                touches[t].extend(hits[t])
            for t,u in zip(times,times[1:]):
                if (u-t) % self.n:
                    same = self.model.new_bool_var(f"same_letter{t}_{u}")
                    self.model.add(self.plain[t] == self.plain[u]).only_enforce_if(same)
                    self.model.add(self.plain[t] != self.plain[u]).only_enforce_if(~same)
                    self.model.add_bool_or([~same, *(h for step in range(t,u) for h in hits[step])])
        for current, moved in zip(by_time,touches):
            if len(current) > 1:
                self.model.add_all_different(current)
            if len(moved) > 4:
                self.model.add(sum(moved) <= 4)

    def check_replay(self, solver):
        plain = [a if type(a) is int else solver.value(a) for a in self.plain]
        readers = [solver.value(r) for r in self.readers]
        moves = []
        for row in self.moves:
            values = [solver.value(x) for x in row]
            move = list(range(self.n))
            for a,b in zip(values[:4],values[4:]):
                if a < self.n:
                    move[a] = b
            assert sorted(move) == list(range(self.n)) and cycle_shape(move) in ((), (3,), (2,2))
            moves.append(move)
        anchor = next(t for t in range(self.length)
                      if all(t in slots for slots in self.traces.values()))
        deck = [-1]*self.n
        for glyph,slots in self.traces.items():
            r = (solver.value(slots[anchor])+anchor)%self.n
            assert deck[r] == -1
            deck[r] = glyph
        spare = iter(range(len(self.traces),self.n))
        deck = [g if g >= 0 else next(spare) for g in deck]
        for a in reversed(plain[:anchor]):
            deck = [deck[moves[a][(i+1)%self.n]] for i in range(self.n)]
        assert tuple(emit(plain,deck,readers,moves)) == self.glyphs


def child(path, cap):
    data = runner.read(path)
    glyphs = data["glyphs"]
    crib = pattern(data["crib"]) if "crib" in data else None
    size = len(set(crib)) if crib is not None else data["size"]
    model = PhasePuzzle(glyphs, data["n"], L1249, crib, size)
    s = cp_model.CpSolver()
    s.parameters.num_search_workers = 1
    s.parameters.max_time_in_seconds = cap
    s.parameters.random_seed = 1479
    status = s.solve(model.model)
    if status == cp_model.MODEL_INVALID:
        raise ValueError(s.solution_info())
    sat = status in (cp_model.OPTIMAL,cp_model.FEASIBLE)
    if sat and data.get("synthetic"):
        model.check_replay(s)
    print(json.dumps(dict(verdict="SAT" if sat else "UNSAT" if status == cp_model.INFEASIBLE
                          else "TIMEOUT")), flush=True)


def controls():
    runner.clock("stage2_phase_controls_before")
    stage0 = runner.read(runner.OUT/"STAGE0.json")
    toys = [f"toy_{i}_{j}_L1249" for i in range(8) for j in (0,2,3)]
    full = [f"full_{i}_one" for i in range(6)]
    jobs, expected = [], {}
    for label in toys+full:
        raw = runner.read(runner.WORK/"jobs"/f"{label}.input.json")
        jid = f"phase_check_{label}"
        jobs.append((jid,dict(glyphs=raw["copies"][0],n=raw["n"],crib=raw["crib"],synthetic=True)))
        expected[jid] = stage0["cases"][label]["expected"]
    for label in ("toy_0_0_L1249", "toy_2_0_L1249", "toy_5_0_L1249", "toy_7_0_L1249"):
        raw = runner.read(runner.WORK/"jobs"/f"{label}.input.json")
        jid = f"phase_free_text_{label}"
        jobs.append((jid,dict(glyphs=raw["copies"][0],n=raw["n"],size=2,synthetic=True)))
        expected[jid] = "SAT"
    out = {label:result for label,result in runner.batch(jobs,job_cap=45,workers=1)}
    assert all(out[k]["verdict"] == v for k,v in expected.items())
    runner.write(runner.OUT/"STAGE2_PHASE_CONTROLS.json",dict(cases=out,expected=expected,
                 version=runner.pin(SELF)))
    runner.clock("stage2_phase_controls_after", checked=len(out))


def refine():
    original = runner.OUT/"STAGE2.json"
    verification = runner.OUT/"STAGE2_PHASE_CONTROLS.json"
    assert runner.read(verification)["version"] == runner.pin(SELF)
    baseline = runner.read(original)["cases"]
    tasks = []
    for row in baseline:
        law = row["arms"][L1249]
        if law["minimum"] is not None or law["verdict"] == "UNSAT":
            continue
        k = law["lower"]
        label = f"size_{row['id']}_{L1249}_{k}_0"
        data = runner.read(runner.WORK/"jobs"/f"{label}.input.json")
        assert not data.get("crib") and data["size"] == k
        tasks.append((row["id"], k, dict(glyphs=data["copies"][0], n=data["n"], size=k,
                                        synthetic=row["cohort"] != "S3")))
    runner.clock("stage2_phase_before", cases=len(tasks), child_cap=TIME)
    index = {row["id"]:row for row in baseline}
    outcomes = []
    metadata = {f"phase_{label}":(label,k) for label,k,_ in tasks}
    jobs = [(f"phase_{label}",data) for label,_,data in tasks]
    for name,result in runner.batch(jobs,job_cap=TIME):
        label,k = metadata[name]
        outcomes.append(dict(id=label, letters_at_most=k, **result))
        arms = index[label]["arms"]
        if result["verdict"] == "SAT":
            arms[L1249].update(minimum=k, upper=k, verdict="SAT")
            if arms[FREE]["upper"] is None or k < arms[FREE]["upper"]:
                arms[FREE].update(upper=k, verdict="SAT")
            if arms[FREE]["upper"] == arms[FREE]["lower"]:
                arms[FREE]["minimum"] = arms[FREE]["lower"]
        elif result["verdict"] == "UNSAT":
            arms[L1249]["lower"] = k+1
            if k == 27:
                arms[L1249]["verdict"] = "UNSAT"
            elif arms[L1249]["upper"] == k+1:
                arms[L1249]["minimum"] = k+1
        runner.write(runner.OUT/"STAGE2_PHASE.json",dict(cases=baseline, outcomes=outcomes,
                     original=runner.pin(original), verification=runner.pin(verification),
                     version=runner.pin(SELF)))
    runner.clock("stage2_phase_after", counts={v:sum(r["verdict"] == v for r in outcomes)
                 for v in ("SAT","UNSAT","TIMEOUT")})


if __name__ == "__main__":
    runner.SCRIPT = SELF
    op = sys.argv[1]
    if op == "solve":
        child(Path(sys.argv[2]),float(sys.argv[3]))
    elif op == "controls":
        controls()
    elif op == "refine":
        refine()
