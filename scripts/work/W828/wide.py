"""Rebuild W753's mask grid. Compare both native paths including control masks."""
import json
from collections import Counter
import random
import subprocess
import time
import model as m
import gaps as g
import span
import practice


def read_log(path):
    counts, results, masks = [], [], []
    cap = None
    for line in path.read_text().splitlines():
        label, *raw = line.split()
        if label == "case":
            results.append([*map(int,raw[:6]),raw[6]])
        elif label == "mask":
            masks.append(int(raw[0]))
        elif label == "total":
            total, nodes, choices, passes, caps, maximum, *depths = map(int, raw)
            assert total == sum(depths)
            counts.append([total, nodes, choices, passes, caps, maximum,
                           {i:x for i,x in enumerate(depths) if x}])
        elif label == "cpu":
            cpu = float(raw[0])
        elif label == "cap":
            cap = int(raw[0])
        else:
            assert label == "block"
    assert len(counts) == 25
    return dict(counts=counts, results=results, masks=masks, cpu=cpu, cap=cap)


def native(jobs, plans, stem, extra=()):
    src = m.BULK/(stem+".txt")
    data = g.block(jobs)
    if plans:
        data += "".join(" ".join(map(str,p))+"\n" for p in plans)
    src.write_text(data)
    paths = [m.BULK/(stem+str(r)+".log") for r in range(2)]
    procs = []
    for r, path in enumerate(paths):
        with src.open() as inp, path.open("w") as out:
            procs.append(subprocess.Popen([m.BULK/"wide", str(r), str(int(bool(plans))),
                                           "120" if plans else ("320" if extra else "650"), *extra], stdin=inp, stdout=out))
    assert [p.wait() for p in procs] == [0, 0]
    a, b = map(read_log, paths)
    if plans:
        for record in (a,b):
            g.audit_masks(record["masks"], [p[:-1] for p in plans])
    if a["cap"] is None and b["cap"] is None:
        assert a["results"] == b["results"]
        for left, right in zip(a["counts"], b["counts"]):
            if plans or left[3] or left[4]:
                assert (left[0], left[3:5]) == (right[0], right[3:5])
            else:
                assert left == right, (left, right)
    return a, b


def controls():
    t0 = time.process_time()
    rng = random.Random(8283)
    jobs, plans, expected = [], [], []
    def add(rows, start, stride, typ, clock, a, ok):
        plans.append((len(jobs), start, stride, typ, clock, a))
        jobs.append((0, 0, rows))
        expected.append(int(ok))

    for case, (frame, texts, codes, digits, a, lang) in enumerate(practice.sample_packets()):
        stride = 81+(case//2)%2
        typ = (case//4)%4
        clock = case//16
        start = 9 if case%2 == 0 else g.LAST
        f = g.mask(start, stride, typ)
        for fixed in (a, -1):
            factors = [a]*70 if fixed >= 0 else [rng.randrange(82) for _ in range(70)]
            rows = []
            for text in texts:
                h = w = j = run = 0
                y = []
                for i, ch in enumerate(text[:136]):
                    z = (codes[ch]+digits[w]+factors[w]*h) % 82
                    y.append(f[(i, i-w, j)[clock]][z])
                    run += codes[ch]
                    j += 1
                    if ch == " ":
                        h, run, j, w = run, 0, 0, w+1
                rows.append(bytes(y))
            add(rows, start, stride, typ, clock, fixed, True)
        add([bytes(f[t][x] for t in range(33)) for x in range(9)],
            start, stride, typ, clock, -1, False)
        # 40 required by any choice.
        add([bytes(f[t][5*i+t] for t in range(5)) for i in range(9)],
            start, stride, typ, clock, -1, False)
        # An independently evaluated first-hit search at the ordinary clock.
        small = [bytes(rng.choices(range(82), k=rng.randrange(4, 13))) for _ in range(9)]
        rows = [bytes(f[t][v] for t,v in enumerate(row)) for row in small]
        for fixed in (a, -1):
            if fixed < 0:
                ok = span.search(small, "last", "P", 1, t0+100)["ok"]
            else:
                ok = m.check(m.endpoints, small, fixed, 36, deadline=t0+100)["ok"]
            assert ok is not None
            add(rows, start, stride, typ, 0, fixed, ok)
    left, right = native(jobs, plans, "control")
    for result in (left, right):
        assert len(result["results"]) == len(expected)
        for idx, (row, want) in enumerate(zip(result["results"], expected)):
            assert row[5] == want, (idx, row, want)
    return dict(checks=Counter(expected), cpu=[time.process_time()-t0,left["cpu"],right["cpu"]])


def main():
    c = controls()
    print("controls", c, flush=True)
    t = time.process_time()
    jobs, audit = g.all_traces()
    expected = len(jobs)+sum(hi-lo+1 for lo,hi,_ in jobs)*24
    primary = json.loads((m.OUT/"decision.json").read_bytes())["unmasked"]
    plans = []
    for s, tag in [(9, "s9"), (82, "s82"), (83, "single")]:
        for typ in range(2):
            f = g.mask(s,81,typ)
            for _, r in m.F.T.YRULES:
                idx, = [i for i,(_,_,group) in enumerate(audit["groups"]) if [s,r] in group]
                rows = [bytes(f[t].index(v) for t,v in enumerate(row)) for row in jobs[idx][2]]
                assert primary[f"{tag}/{r}/{'WI'[typ]}"] == m.F.digest(b"|".join(rows))
                plans.append([idx, s, 81, typ, 0, -1])
    print("traces", len(jobs), "menu", expected, flush=True)
    for check in native(jobs, plans, "matched"):
        assert [x[5] for x in check["results"]] == [0]*36
    a,b = native(jobs, None, "grid")
    summary = dict(controls=c, audit=audit, matched=plans, cpu=time.process_time()-t,
                   planned=expected, A=a, B=b)
    m.save("wide.json", summary)
    for record in (a,b):
        print(record["cpu"], record["cap"], len(record["results"]),
              [sum(row[j] for row in record["counts"]) for j in range(5)])
        if record["cap"] is None:
            assert sum(row[0] for row in record["counts"]) == expected


if __name__ == "__main__":
    main()
