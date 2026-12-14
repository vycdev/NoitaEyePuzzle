"""Standalone W753 prefix proof. From root: python3 -B scripts/work/W753/certificate.py

No local imports. Only the CSV, the public generator constants and the 36
fixed histories are needed for the search. --compare checks an earlier
independent receipt. No key or plaintext is constructed.
"""
import csv
from functools import lru_cache
import json
from pathlib import Path
import sys
import time

OUT=Path("results/work/W753")
NAMES="east1 west1 east2 west2 east3 west3 east4 west4 east5".split()
LABELS="E1 W1 E2 W2 E3 W3 E4 W4 E5".split()
CLOCK=time.process_time()
P=2147483647
count=int.bit_count if hasattr(int,"bit_count") else lambda x:bin(x).count("1")


def perm(size,skip,draws):
    v=list(range(size))
    for j in range(draws):
        i=size-1-j
        s=pow(16807,skip+j+1,P)*234899046%P
        r=(2*i*s+P)//(2*P)
        v[r],v[i]=v[i],v[r]
    return v


def rank(deck,wire,rule):
    deck=deck[:]
    header=3 if rule=="c3" or rule.startswith("F2") else 1
    prev=5 if header==3 else deck[0]
    if rule.startswith("F2"):
        j=deck.index(5)
        deck[0],deck[j]=deck[j],deck[0]
    ranks=[]
    for x in wire[header:]:
        assert x!=prev
        slot=deck.index(x)
        if rule.startswith("c"):
            ranks.append(slot-(deck.index(prev)<slot))
        else:
            assert slot
            ranks.append(slot-1)
            deck[slot]=deck[0]
            deck[0]=x
            if rule.endswith("1"):
                deck=[x]+deck[1+slot:]+deck[1:1+slot]
        prev=x
    return ranks


def packets():
    wires=[[] for _ in NAMES]
    with open("data/derived/trigrams.csv",newline="") as src:
        for record in csv.DictReader(src):
            row=wires[NAMES.index(record["message"])]
            assert len(row)==int(record["index"])
            row.append(int(record["digits_base5"],5))
    for tag,stop in [("s9",9),("s82",82),("single",83)]:
        deck=perm(83,0,stop)
        assert [r[0] for r in wires]==deck[74:]
        q=[perm(82,stop+81*t,81) for t in range(max(map(len,wires))-1)]
        for rule in ["c1","c3","F2U0","F2U1","F3U0","F3U1"]:
            y=[rank(deck,w,rule) for w in wires]
            for orientation in "WI":
                rows=[bytes(q[t].index(v) if orientation=="W" else q[t][v]
                            for t,v in enumerate(row)) for row in y]
                yield "/".join([tag,rule,orientation]),rows


def proof(rows,certificate=False):
    # For every possible space value, take the earliest occurrence.
    # An absent space forces the whole remainder into the ordinary ranks.
    ends=tuple(map(len,rows))
    @lru_cache(None)
    def steps(i,p):
        letter=0
        hits={}
        for t in range(p,ends[i]):
            z=rows[i][t]
            if z not in hits:
                hits[z]=(t+1,letter)
                letter|=1<<z
        return [hits.get(v,(ends[i],letter)) for v in range(82)]

    records=[]
    seen={}
    def node(pos):
        if pos==ends:
            return None  # a successful segmentation
        if pos in seen:
            return seen[pos]
        index=len(seen)
        assert index<2_000_000 and time.process_time()-CLOCK<1500
        seen[pos]=index
        entries=[]
        if certificate:
            records.append([pos,entries])
        active=[(i,steps(i,p)) for i,p in enumerate(pos) if p<ends[i]]
        for b in range(82):
            mask=0
            next_pos=list(pos)
            for i,edges in active:
                next_pos[i],letters=edges[b]
                mask|=letters
                if count(mask)>=37:
                    entries.append(37)  # saturated cardinality
                    break
            else:
                child=node(tuple(next_pos))
                if child is None:
                    return None
                entries.append(-1-child)
        return index
    excluded=node((0,)*len(rows)) is not None
    if certificate:
        assert excluded and all(len(entry)==82 for pos,entry in records)
        return records
    return excluded


def main():
    pk=dict(packets())
    longest=max(len(row) for rows in pk.values() for row in rows)
    @lru_cache(None)
    def cut(name,mask,h):
        return proof([row[:h] for i,row in enumerate(pk[name]) if mask>>i&1])

    # The full-data decisions come from this file, not an earlier screen.
    statuses={name:"".join("N" if cut(name,m,longest) else "Y" for m in range(1,512))
              for name in pk}
    print("full subsets checked",time.process_time()-CLOCK,flush=True)
    def boundary(test,upper):
        low=0
        assert test(upper)
        while upper>low+1:
            mid=(upper+low)//2
            if test(mid):
                upper=mid
            else:
                low=mid
        assert test(upper) and not test(upper-1)
        return upper

    @lru_cache(None)
    def all_dead(m,h):
        return all(cut(name,m,h) for name in pk)
    totals={}
    intact={name:boundary(lambda h:cut(name,511,h),longest) for name in pk}
    for size in (9,8,7):
        group=[m for m in range(1,512) if count(m)==size]
        bound=boundary(lambda h:all(all_dead(m,h) for m in group),longest)
        witness=next([m,name] for m in group for name in pk if not cut(name,m,bound-1))
        totals[9-size]=[bound,witness]
    print("suffix tolerance",totals,flush=True)
    # Product ties go to smaller subsets, then lower subset index.
    best=(9*longest,9,511)
    for m in sorted(range(1,512),key=lambda x:(-count(x),x)):
        k=count(m)
        if not all_dead(m,longest):
            continue
        high=min(longest,best[0]//k)
        if not all_dead(m,high):
            continue
        h=boundary(lambda t:all_dead(m,t),high)
        best=min(best,(k*h,k,m))
    area,k,m=best
    h=area//k
    certificate={name:proof([row[:h] for i,row in enumerate(rows) if m>>i&1],True)
                 for name,rows in pk.items()}
    names=[label for i,label in enumerate(LABELS) if m>>i&1]
    result=dict(area=area,panels=names,mask=m,h=h,retained=totals,thresholds=intact,
                subsets=statuses,calls=cut.cache_info().misses,proofs=certificate)
    if "--compare" in sys.argv:
        previous=json.loads((OUT/"cover.json").read_bytes())["records"]
        for name in pk:
            assert statuses[name]==previous[name]["cells"]
            assert intact[name]==previous[name]["first_failure"]
    result["cpu"]=time.process_time()-CLOCK
    print(best,names,h,sum(map(len,certificate.values())),result["cpu"],flush=True)
    if "--save" in sys.argv:
        (OUT/"certificate.json").write_text(json.dumps(result,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
