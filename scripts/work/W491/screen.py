"""W491. Run from repository root with assertions enabled."""
import csv
import hashlib
import itertools as it
import json
import random
from collections import Counter
from pathlib import Path

OUT = Path("results/work/W491")
ORDER = "E1 W1 E2 W2 E3 W3 E4 W4 E5".split()
WALL = ["E3", "E4", "W4", "E5"]
PAIRS = list(it.combinations(range(4), 2))


def code(x):
    labels = {}
    return tuple(labels.setdefault(a, len(labels)) for a in x)


def conflicts(x, y):
    assert len(x) == len(y)
    return [(i, j) for i, j in it.combinations(range(len(x)), 2)
            if (x[i] == x[j]) != (y[i] == y[j])]


def inputs():
    source = json.loads(Path("data/derived/messages.json").read_text())["messages"]
    with open("data/derived/trigrams.csv") as f:
        csv_rows = list(csv.DictReader(f))
    panels, physical = {}, {}
    for p in ORDER:
        name = ("east" if p[0] == "E" else "west") + p[1]
        m = source[name]
        rows = m["rows"]
        cells = [r for r in csv_rows if r["message"] == name]
        panels[p] = [int(r["value"]) for r in cells]
        assert panels[p] == m["values"] and panels[p][1] == 66
        # Group by band and physical half-column. Read each triangle from
        # its horizontal pair towards its apex, reversing downward pairs.
        groups = {}
        for r, line in enumerate(rows):
            for c, v in enumerate(line):
                g = (r // 2, (2*c + r%2)//3)
                groups.setdefault(g, []).append((r, c, v))
        assert len(groups) == len(cells) == len(m["trigrams"])
        values = []
        for i, ((band, k), triple) in enumerate(sorted(groups.items())):
            assert len(triple) == 3
            triple.sort(reverse=bool(k%2))
            digits = ''.join(str(v) for r, c, v in triple)
            val = int(digits, 5)
            t = m["trigrams"][i]
            assert t["coordinates"] == [[r, c] for r, c, v in triple]
            assert t["digits"] == list(map(int, digits)) and t["value"] == val
            assert list(cells[i].values()) == [name, str(i), str(band),
                                                 ("up", "down")[k%2], digits, str(val)]
            values.append(val)
        physical[p] = values
    assert sum(map(len, panels.values())) == len(csv_rows) == 1036
    alphabet = sorted(set.union(*(set(x[1:]) for x in panels.values())))
    assert len(alphabet) == 83
    atlas = json.loads(Path("results/eye_passage_context_atlas_20261029/ATLAS.json").read_text())["rows"]
    assert len(atlas) == 18
    for row in atlas:
        legs = [physical[p][a+1:b+1] for p,(a,b) in zip(row["bodies"],row["coordinates"])]
        assert not conflicts(*legs)
        assert all(list(code(x)) == row["core_signature"] for x in legs)
        assert sorted(set(zip(*legs))) == list(map(tuple, row["forward_map"]))
    return panels, physical, alphabet, atlas


def flank(x, a, b):
    core = x[a:b]
    return [core.count(x[a-1]), core.count(x[b])]


def counts(rows):
    return [sum(v >= 2 for v in column) for column in zip(*rows)]


def extend(cores, labels, side):
    return [code([y]+x if side == 0 else x+[y]) for x,y in zip(cores,labels)]


def check():
    core = [0,1,2,1,3,4,0,5] + list(range(6,26))
    cores = [[(v+i)%83 for v in core] for i in range(4)]
    xs = [[50+i]+c+[1+i] for i,c in enumerate(cores)]
    assert counts([flank(x,1,29) for x in xs]) == [0,4]
    assert len(set(extend(cores,[50,51,52,53],0))) == 1
    assert len(set(extend(cores,[1,2,3,4],1))) == 1
    xs[0][0] = 1
    assert counts([flank(x,1,29) for x in xs]) == [1,4]
    assert len(set(extend(cores,[1,51,52,53],0))) == 2
    broken = list(core)
    broken[3] = 40
    assert conflicts(core,broken) == [(1,3)] and code(core) != code(broken)


def register(panels, physical, starts):
    cores = [panels[p][s:s+28] for p,s in zip(WALL,starts)]
    replay = [physical[p][s:s+28] for p,s in zip(WALL,starts)]
    codes = list(map(code,cores))
    mismatch = {}
    for i,j in PAIRS:
        bad = conflicts(replay[i],replay[j])
        assert (not bad) == (codes[i] == codes[j])
        mismatch[WALL[i]+"-"+WALL[j]] = bad
    return dict(starts=starts, codes=codes, conflicts=mismatch,
                frequencies=[flank(panels[p],s,s+28) for p,s in zip(WALL,starts)],
                flanks=[[panels[p][s-1],panels[p][s+28]] for p,s in zip(WALL,starts)])


def edits(panels, starts, alphabet):
    cores = [panels[p][s:s+28] for p,s in zip(WALL,starts)]
    result = []
    for side in range(2):
        indices = [s+(-1,28)[side] for s in starts]
        labels = [panels[p][k] for p,k in zip(WALL,indices)]
        base = extend(cores, labels, side)
        for i,(p,k) in enumerate(zip(WALL,indices)):
            x = panels[p]
            candidates = sorted(set(alphabet)-set(x[k-1:k+2]))
            surviving = []
            pairs = Counter()
            hits = 0
            for v in candidates:
                y = labels[:]
                y[i] = v
                shapes = extend(cores,y,side)
                hits += cores[i].count(v) >= 2
                if len(set(shapes)) == 1:
                    surviving.append(v)
                for j in range(4):
                    if i != j:
                        pairs[WALL[j]] += shapes[i] == shapes[j]
            result.append(dict(panel=p, index=k, side="LR"[side], value=x[k],
                               rank=alphabet.index(x[k]), frequency=cores[i].count(x[k]),
                               repeats=sorted(v for v,n in Counter(cores[i]).items() if n>=2),
                               base_pairs=[WALL[j] for j in range(4) if j!=i and base[i]==base[j]],
                               base_joint=len(set(base))==1, legal=candidates,
                               hit_edits=hits, joint=surviving, pairs=pairs))
    return result


def rng(arm, case):
    return random.Random(int.from_bytes(hashlib.sha256(f"W491|{arm}|{case}".encode()).digest(),"big"))


def draw(panels, starts, randomizer):
    packet = {}
    attempts = []
    for p in ORDER:
        x = panels[p]
        s = starts.get(p,len(x))
        free = list(range(25,s))+list(range(s+28,len(x)))
        values = [x[k] for k in free]
        y = x[:]
        n = 0
        while True:
            n += 1
            randomizer.shuffle(values)
            for k,v in zip(free,values):
                y[k] = v
            if all(a != b for a,b in zip(y[1:],y[2:])):
                break
        assert Counter(y)==Counter(x) and y[:25]==x[:25] and y[s:s+28]==x[s:s+28]
        packet[p] = y
        attempts.append(n)
    return packet, attempts


def main():
    check()
    panels, physical, alphabet, atlas = inputs()
    regs = [register(panels,physical,s) for s in ([63,72,75,73],[63,68,71,69])]
    verified, = [r for r in regs if not any(r["conflicts"].values())]
    starts = dict(zip(WALL,verified["starts"]))
    table = edits(panels, verified["starts"], alphabet)
    left,right = counts(verified["frequencies"])
    hist = Counter()
    samples = []
    for case in range(999):
        packet, attempts = draw(panels, starts, rng("N",case))
        l,r = counts([flank(packet[p],s,s+28) for p,s in starts.items()])
        hist[r-l] += 1
        samples.append([l,r,attempts])
    tail = sum(n for d,n in hist.items() if d >= right-left)
    result = dict(registrations=regs, edits=table, observed=[left,right], histogram=hist,
                  tail=tail, p=(tail+1)/1000, samples=samples)
    (OUT/"screen.json").write_text(json.dumps(result,separators=(',',':'))+'\n')
    print(regs)
    for row in table:
        print({k:len(v) if k in ('legal','joint') else v for k,v in row.items()})
    print(left,right,hist,tail)


if __name__ == "__main__":
    main()
