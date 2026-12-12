"""Separate consequences of prior observations from new comparisons."""
from collections import Counter
import itertools as it
import json
from screen import OUT, WALL, inputs, code, conflicts, draw, rng
from slide import START, replay
from exact import summary, law

HITS = {1,12,18}


def sites():
    for p,s in START.items():
        for side,k in enumerate([s-1,s+28]):
            yield p,side,k


def verify(data, atlas):
    for row in atlas:
        legs = [data[p][a+1:b+1] for p,(a,b) in zip(row["bodies"],row["coordinates"])]
        if code(legs[0]) != code(legs[1]):
            return False
    return True


def prior(data):
    return (data["E3"][62]==data["E3"][78] and
            data["E4"][71] not in data["E4"][72:100] and
            data["E4"][100]==data["E4"][90]==data["E4"][94])


def hit(x,s,k):
    return x[s:s+28].count(x[k])>=2


def witnesses(data,atlas,alphabet):
    # Forbid altering any of the four cores, or the prefix.
    result = {}
    for p,side,k in sites():
        x,s = data[p],START[p]
        obs = hit(x,s,k)
        record = {"hit":obs}
        for swap in (False,True):
            valid = []
            for j in (range(25,len(x)) if swap else alphabet):
                if swap and s<=j<s+28:
                    continue
                y = x[:]
                y[k] = x[j] if swap else j
                if swap:
                    y[j] = x[k]
                if hit(y,s,k)==obs or any(a==b for a,b in zip(y[1:],y[2:])):
                    continue
                packet = {**data,p:y}
                if verify(packet,atlas) and prior(packet):
                    assert not swap or Counter(x)==Counter(y)
                    for row in atlas:
                        assert not conflicts(*(packet[q][a+1:b+1]
                                               for q,(a,b) in zip(row["bodies"],row["coordinates"])))
                    valid.append(j)
            record["swap" if swap else "edit"] = valid
        result[f"{p}.{k}"] = record
    return result


def project(data,atlas):
    # Only propagate consequences of known comparisons, never infer
    # a new inequality from failure to propagate equality.
    facts = {}
    for p,k in [("E3",62),("E4",71),("E4",100)]:
        for i in range(START[p],START[p]+28):
            facts[p,k,i] = (data[p][k]==data[p][i],[])
    old = -1
    while old!=len(facts):
        old = len(facts)
        for row in atlas:
            for t in (0,1):
                p,q = row["bodies"][t],row["bodies"][1-t]
                a,b = row["coordinates"][t]
                delta = row["coordinates"][1-t][0]-a
                for (wall,k,i),(value,path) in list(facts.items()):
                    if p==wall and a<k<=b and a<i<=b:
                        key = (q,k+delta,i+delta)
                        assert value==(data[q][k+delta]==data[q][i+delta])
                        facts.setdefault(key,(value,path+[row["id"]]))
    result = {}
    for p,side,k in sites():
        s = START[p]
        offsets = {}
        for i in range(28):
            if (p,k,s+i) in facts:
                offsets[i] = facts[p,k,s+i]
        result[f"{p}.{k}"] = offsets
    return result


def signature_check(data,atlas):
    # For each side model each flank by a first offset or absence.
    # Preserve all aligned restrictions between flank and core only.
    shape = code(data["E3"][63:91])
    indices = sorted({shape.index(v) for v in shape}|{-1})
    possible = {}
    for side in range(2):
        delta = (-1,28)[side]
        edges = []
        for row in atlas:
            p,q = row["bodies"]
            if p not in WALL or q not in WALL:
                continue
            (a,b),(c,d) = row["coordinates"]
            if a-START[p]!=c-START[q] or not a<START[p]+delta<=b:
                continue
            visible = {shape.index(shape[i]) for i in range(28) if a<START[p]+i<=b}
            edges.append((WALL.index(p),WALL.index(q),visible))
        domains = [[15],[-1],indices,indices] if not side else [indices,[18],indices,indices]
        valid = [combo for combo in it.product(*domains) if all(
            combo[i]==combo[j] or (combo[i] not in vis and combo[j] not in vis)
            for i,j,vis in edges)]
        for p,col in zip(WALL,zip(*valid)):
            possible[f"{p}.{START[p]+delta}"] = sorted(set(col))
    return possible


def shifted(panel,s,d):
    # The discarded endpoint is singleton. A replacement must be
    # absent among the remaining 27 to keep exactly three doubletons.
    if d==-1:
        return panel[s-1] not in panel[s:s+27]
    return panel[s+28] not in panel[s+1:s+28]


def exact():
    obj = json.loads((OUT/"exact.json").read_text())
    tables = [{tuple(map(int,k.split(','))):v for k,v in t.items()} for t in obj["tables"]]
    a,b,c,d = tables
    restriction = [a,{k:v for k,v in b.items() if k[1]==18},c,d]
    results = {"E4":summary(law(restriction,HITS,"N")),
               "E4P09":summary(law(restriction,HITS,"pair"))}
    prior_tables = [{k:v for k,v in a.items() if k[0]==15},
                    {k:v for k,v in b.items() if k==(-1,18)},c,
                    {k:v for k,v in d.items() if k[0] in (-1,26,27)}]
    results["prior"] = summary(law(prior_tables,HITS,"pair"))
    aggregated = Counter()
    for (l,r),v in a.items():
        others = [{(x,y):n for (x,y),n in t.items()
                   if not (l in (-1,27) and x in (-1,27))
                   and not (r in (-1,0) and y in (-1,0))} for t in tables[1:]]
        aggregated.update(law([{(l,r):v}]+others,HITS,"N"))
    results["no_shift"] = summary(aggregated)
    for result in results.values():
        result["mass"] = result["total"]/obj["N"]["total"]
    return results


def main():
    data,_,alphabet,atlas = inputs()
    assert verify(data,atlas) and prior(data)
    for case in range(999):
        packet,_ = draw(data,START,rng("N",case))
        for p,s in START.items():
            found = replay(packet[p])
            for d in (-1,1):
                assert shifted(packet[p],s,d)==(s+d in found)
    projection = project(data,atlas)
    sig = signature_check(data,atlas)
    w = witnesses(data,atlas,alphabet)
    for key,values in sig.items():
        rec = w[key]
        print(key,values,rec)
        assert (len({i in HITS for i in values})==2)==bool(rec["swap"])
    result = exact()
    for k,v in result.items():
        print(k,v["p"],v["zero_left"],v["mass"])
    (OUT/"exposure.json").write_text(json.dumps(dict(comparisons=projection,
             domains=sig,witnesses=w,conditional=result))+'\n')


if __name__=="__main__":
    main()
