"""Look for a counterexample to the proposed explanation of flank fragility."""
from collections import Counter
from itertools import combinations
import json
from screen import OUT, inputs, code, WALL
from slide import scan, crop, audit, placements, START, replay
from length import find


def metrics(groups):
    return (sum(len(ks) for g in groups.values() for ks in g.values()),
            len(groups),placements(groups,2))


def trial(data,alphabet,full=False):
    x = data["E3"]
    result = []
    for k,target in [(62,{3:58,2:1,1:21}),(91,{1:80})]:
        hist = Counter()
        for v in alphabet:
            if v in x[k-1:k+2]:
                continue
            y = x[:]
            y[k] = v
            if full:
                groups = audit({**data,"E3":y})
                matches = placements(groups,4)
                assert placements(crop(groups),4)==matches
                count = sum(map(len,matches.values()))
            else:
                count = sum(1 for links in replay(y).values() if links in common)
            hist[count] += 1
        if hist!=target:
            return None
        result.append(hist)
    return result


def search(data,alphabet,atlas):
    x = data["E3"]
    starts = [k for k in range(25,len(x)) if not 61<=k<=92]
    donors = [k for k in starts if x[63:91].count(x[k])>=2]
    base = metrics(scan(data))
    stages = Counter()
    for extra in (False,True):
        for d in donors:
            for pair in (combinations(starts,2) if extra else [()]):
                y = x[:]
                y[d],y[62] = y[62],y[d]
                if extra:
                    i,j = pair
                    if y[i]==y[j]:
                        continue
                    y[i],y[j] = y[j],y[i]
                stages["tested"] += 1
                if any(a==b for a,b in zip(y[1:],y[2:])):
                    continue
                stages["legal"] += 1
                packet = {**data,"E3":y}
                if len(replay(y))!=len(replay(x)):
                    continue
                groups = scan(packet)
                if metrics(groups)!=base or metrics(crop(groups))!=base:
                    continue
                stages["scan"] += 1
                if not trial(packet,alphabet):
                    continue
                stages["edit"] += 1
                if find(packet,28)!=[tuple(START.items())] or find(packet,29):
                    continue
                assert Counter(y)==Counter(x) and y[63:91].count(y[62])==2
                for row in atlas:
                    for p,(a,b) in zip(row["bodies"],row["coordinates"]):
                        assert list(code(packet[p][a+1:b+1]))==row["core_signature"]
                assert metrics(audit(packet))==base
                histogram = trial(packet,alphabet,True)
                assert histogram
                return dict(stages=stages,donor=d,extra=pair,histogram=histogram,
                            changes=[[i,a,b] for i,(a,b) in enumerate(zip(x,y)) if a!=b])
    return dict(stages=stages)


if __name__=="__main__":
    data,_,alphabet,atlas = inputs()
    common = set.intersection(*(set(replay(data[p]).values()) for p in WALL[1:]))
    assert trial(data,alphabet)
    report = search(data,alphabet,atlas)
    print(report)
    (OUT/"witness.json").write_text(json.dumps(report)+'\n')
