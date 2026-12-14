"""Descriptive context only: same machinery with 20 random 31-bit companion seeds (Python Random(691))."""
import json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w691lib as A
t0 = time.time()
wires = A.load_wires()
decks = {"D": A.pm_deal(82)[0], "D9": A.pm_deal(9)[0]}
import random
rnd = random.Random(691)
seeds = [rnd.randrange(1, 2**31) for _ in range(20)]
out = {"seeds": seeds, "per_machine": {}}
mins, runs = [], []
for sd in seeds:
    A.SEEDS["ctx"] = sd
    for deck in A.DECKS:
        for m in A.MACHINES:
            for g in A.GENS:
                for st in A.STARTS:
                    dec = A.decode_setting(deck, "ctx", m, g, st, wires, decks)
                    d = [len(set(r)) for r in dec]
                    out["per_machine"].setdefault(m, []).append(min(d))
                    mins.append(min(d))
                    for Asz in (27, 30):
                        for r in dec:
                            s = "".join("x" if 1 <= x <= Asz else "." for x in r)
                            runs.append(max((len(q) for q in re.findall("x+", s)), default=0))
out["min_distinct_per_setting"] = dict(min=min(mins), median=sorted(mins)[len(mins)//2], max=max(mins), n=len(mins))
out["per_machine"] = {k: [min(v), max(v)] for k, v in out["per_machine"].items()}
out["longest_legal_run"] = dict(max=max(runs), median=sorted(runs)[len(runs)//2])
out["seconds"] = round(time.time() - t0, 1)
json.dump(out, open(os.path.join(A.HERE, "..", "results", "w691_context.json"), "w"), indent=1)
print(out["min_distinct_per_setting"], out["per_machine"], out["longest_legal_run"], out["seconds"])
