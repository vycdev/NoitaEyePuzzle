"""Two-letter free-move check using partial bijections, for Stage 2 only."""
from collections import defaultdict
from itertools import permutations
import json
from pathlib import Path
import random
import sys

import z3

from cl1479_model import FREE, pattern
import cl1479_run as runner

SELF = Path(__file__).resolve()
LIMIT = 300


def solve(data, cap):
    glyphs = pattern(data["glyphs"])
    crib = pattern(data["crib"]) if "crib" in data else None
    n = data["n"]
    bits = (n-1).bit_length()
    coord = z3.BitVecSort(bits)
    solver = z3.SolverFor("QF_UFBV")
    solver.set(timeout=int(1000*cap), threads=1, random_seed=1479)

    forward = [z3.Function(f"forward{i}", coord, coord) for i in range(2)]
    backward = [z3.Function(f"backward{i}", coord, coord) for i in range(2)]
    # Arbitrary slot conjugation fixes both readers. Letter renaming fixes
    # the first letter. There is no rotation constraint in this arm.
    if crib is None:
        text = [z3.BoolVal(False)] + [z3.Bool(f"a{t}") for t in range(1,len(glyphs))]
    else:
        assert len(set(crib)) == 2
        text = [z3.BoolVal(bool(a)) for a in crib]
    reader_zero, reader_one = z3.BitVecVal(0,bits),z3.BitVecVal(1,bits)

    appearances = defaultdict(list)
    for t,g in enumerate(glyphs):
        appearances[g].append(t)
    center = min(range(len(glyphs)), key=lambda t: sum(
        max(v[-1],t)-min(v[0],t) for v in appearances.values()))
    trajectories = {}
    for g,times in appearances.items():
        lo,hi = min(times[0],center),max(times[-1],center)
        slots = {t:z3.BitVec(f"g{g}_t{t}",bits) for t in range(lo,hi+1)}
        trajectories[g] = slots
        if n < 1 << bits:
            solver.add(*(z3.ULT(s,n) for s in slots.values()))
        for t in times:
            solver.add(slots[t] == z3.If(text[t],reader_one,reader_zero))
        for t in range(lo,hi):
            prev,nxt = slots[t],slots[t+1]
            solver.add(nxt == z3.If(text[t],forward[1](prev),forward[0](prev)))
            solver.add(prev == z3.If(text[t],backward[1](nxt),backward[0](nxt)))
    if len(trajectories) > 1:
        solver.add(z3.Distinct(*[p[center] for p in trajectories.values()]))
    status = solver.check()

    if data.get("synthetic") and status == z3.sat:
        model = solver.model()
        letters = [int(z3.is_true(model.eval(t,model_completion=True))) for t in text]
        partial = [dict(),dict()]
        for trail in trajectories.values():
            coords = {t:model.eval(x,model_completion=True).as_long() for t,x in trail.items()}
            for t,x in coords.items():
                if t+1 in coords:
                    y = coords[t+1]
                    assert partial[letters[t]].setdefault(x,y) == y
        moves = []
        for row in partial:
            assert len(set(row.values())) == len(row)
            spare = sorted(set(range(n))-set(row.values()))
            moves.append([row[s] if s in row else spare.pop(0) for s in range(n)])
        deck = [-1]*n
        for g,trail in trajectories.items():
            s = model.eval(trail[center],model_completion=True).as_long()
            assert deck[s] < 0
            deck[s] = g
        extra = iter(range(len(trajectories),n))
        deck = [g if g >= 0 else next(extra) for g in deck]
        for a in reversed(letters[:center]):
            deck = [deck[moves[a][s]] for s in range(n)]
        assert whole_deck(letters,deck,moves,(0,1)) == glyphs

    return "SAT" if status == z3.sat else "UNSAT" if status == z3.unsat else "TIMEOUT"


def whole_deck(crib, deck, moves, readers):
    glyphs = []
    for a in crib:
        glyphs.append(deck[readers[a]])
        result = [-1]*len(deck)
        for j,v in enumerate(deck):
            result[moves[a][j]] = v
        deck = result
    return pattern(glyphs)


def verify():
    runner.clock("stage2_uf_controls_before")
    rng = random.Random(14790420261119)
    n = 4
    moves = list(permutations(range(n)))
    queries, expected = [], {}
    for i in range(16):
        crib = [0,1] + rng.choices(range(2), k=7+i%3)
        glyphs = whole_deck(crib,range(n),rng.sample(moves,2),(0,rng.randrange(1,n)))
        wrong = pattern(rng.choices(range(n), k=len(crib)))
        for kind,seq,verdict in (("true",glyphs,"SAT"),("other",wrong,None)):
            label = f"uf_{i}_{kind}"
            if verdict is None:
                fits = any(whole_deck(crib,range(n),(a,b),(0,r)) == seq
                           for a in moves for b in moves for r in range(1,n))
                verdict = "SAT" if fits else "UNSAT"
            expected[label] = verdict
            queries.append((label,dict(n=n,crib=crib,glyphs=seq,synthetic=True)))
        if i < 4:
            label = f"uf_{i}_free_text"
            expected[label] = "SAT"
            queries.append((label,dict(n=n,glyphs=glyphs,synthetic=True)))
    for case in ("plant_en0","c0nd_fi0"):
        label = f"uf_full_{case}"
        payload = runner.read(runner.WORK/"jobs"/f"size_{case}_L1249_2_0.input.json")
        queries.append((label,dict(n=83,glyphs=payload["copies"][0],synthetic=True)))
        expected[label] = "SAT"
    rows = dict(runner.batch(queries,job_cap=70,workers=1))
    assert all(rows[k]["verdict"] == v for k,v in expected.items())
    runner.write(runner.OUT/"STAGE2_UF_CONTROLS.json",dict(rows=rows,expected=expected,
                 version=runner.pin(SELF),z3=z3.get_version_string()))
    runner.clock("stage2_uf_controls_after", checked=len(rows))


def target():
    control = runner.OUT/"STAGE2_UF_CONTROLS.json"
    primary = runner.OUT/"STAGE2.json"
    assert runner.read(control)["version"] == runner.pin(SELF)
    tasks = []
    for row in runner.read(primary)["cases"]:
        arms = row["arms"]
        if (row["cohort"] != "S3" or arms[FREE]["minimum"] is not None or
                arms[FREE]["lower"] != 2):
            continue
        label = row["id"]
        payload = runner.read(runner.WORK/"jobs"/f"size_{label}_free_2_0.input.json")
        tasks.append((label,dict(n=83,glyphs=payload["copies"][0],synthetic=False)))
    runner.clock("stage2_uf_before", count=len(tasks))
    rows = dict(runner.batch(tasks,job_cap=LIMIT,workers=1))
    runner.write(runner.OUT/"STAGE2_UF.json",dict(rows=rows,letters_at_most=2,law=FREE,
                 original=runner.pin(primary),controls=runner.pin(control),version=runner.pin(SELF)))
    runner.clock("stage2_uf_after", results={k:v["verdict"] for k,v in rows.items()})


if __name__ == "__main__":
    runner.SCRIPT = SELF
    stage = sys.argv[1]
    if stage == "solve":
        print(json.dumps(dict(verdict=solve(runner.read(Path(sys.argv[2])),
                                            float(sys.argv[3])))), flush=True)
    elif stage == "controls":
        verify()
    elif stage == "target":
        target()
