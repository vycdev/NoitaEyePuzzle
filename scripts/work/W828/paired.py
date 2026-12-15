"""Last uncovered changing-slope interval. Allow full chart replacement every pair."""
import json
import random
import time
from collections import Counter
import model as m
import gaps as g
import practice
import shared


def direct(rows):
    # Independent endpoints. With all initial sums equal there is only one
    # free effective digit. At later words materialize candidate digit sets.
    def go(at,used,w):
        if not at:
            return True
        byrow=[]
        for i,p,h in at:
            v=rows[i]
            options={}
            for b in range(82):
                word,_,tail=v[p:].partition(bytes([b]))
                diff=[(x-b)%82 for x in word]
                if not 1<=len(diff)<=32 or len(used.union(diff))>36:
                    continue
                options[b]=(set(diff),[(i,len(v)-len(tail),sum(diff))] if tail else [])
            byrow.append((h,options))
        for a in range(82 if w else 1):
            common=set.intersection(*({(b-a*h)%82 for b in opts} for h,opts in byrow))
            for d in common:
                letters=used.copy()
                live=[]
                for h,opts in byrow:
                    values,child=opts[(d+a*h)%82]
                    letters.update(values)
                    live.extend(child)
                if len(letters)<=36 and go(live,letters if w%2==0 else set(),w+1):
                    return True
        return False
    return go([(i,0,0) for i in range(len(rows))],set(),0)


def controls():
    t0=time.process_time()
    rng=random.Random(82811)
    plans,jobs,want=[],[],[]
    def add(rows,s,stride,typ,clock,x,y):
        plans.append((len(jobs),s,stride,typ,clock))
        jobs.append((0,0,rows))
        want.append((x,y))
    for j,(frame,texts,code,digits,factor,lang) in enumerate(practice.sample_packets()):
        s,stride,typ,clock=(9 if lang else g.LAST),81+(j//2)%2,(j//4)%4,j//16
        f=g.mask(s,stride,typ)
        charts=[]
        for _ in range(34):
            table=dict(zip(code,rng.sample(range(1,82),len(code))))
            table[" "]=0
            charts.append(table)
        a=[rng.choice([1,41,81,17,2,68]) for _ in digits]
        packet=[]
        for text in texts:
            w=h=run=l=0
            row=[]
            for t,ch in enumerate(text[:136]):
                x=charts[w//2][ch]
                z=(digits[w]+a[w]*h+x)%82
                row.append(f[(t,t-w,l)[clock]][z])
                l+=1
                run+=x
                if x==0:
                    h,run,w,l=run,0,w+1,0
            packet.append(bytes(row))
        add(packet,s,stride,typ,clock,1,None)
        # Each panel has four private letter values. The only possible
        # shared marker is at 32 letters, and each sum is zero.
        forced=[]
        for i in range(9):
            row=[]
            for w,key in enumerate((7,53,11)):
                x=1+2*i+18*(w//2)
                for l,v in enumerate([x,82-x,x+1,81-x]*8+[0]):
                    t=len(row)
                    row.append(f[(t,t-w,l)[clock]][(key+v)%82])
            forced.append(bytes(row))
        add(forced,s,stride,typ,clock,1,0)
        short=[bytes(rng.choices(range(82),k=rng.randint(6,15))) for i in range(9)]
        add([bytes(f[t][v] for t,v in enumerate(row)) for row in short],
            s,stride,typ,0,int(direct(short)),None)
    data=g.block(jobs)+"".join(" ".join(map(str,p))+"\n" for p in plans)
    pair=shared.launch(data,-1,-1,50,"pairtest","paired")
    counts=Counter()
    for i,rec in enumerate(pair[0]["rows"]):
        x,y=rec[-2:]
        a,b=want[i]
        assert a==x and (b is None or y==b),(i,a,b,x,y)
        counts[f"{x},{y}"]+=1
    assert sum(counts.values())==len(want)
    return dict(counts=counts,cpu=[time.process_time()-t0,*(r["cpu"] for r in pair)])


def main():
    c=controls()
    print(c,flush=True)
    t0=time.process_time()
    old=json.loads((m.OUT/"shared.json").read_text())
    part=old["intervals"][0]
    assert not part["A"]["rows"] and not part["B"]["rows"]
    start=min(part[r]["cap"] or part["hi"] for r in "AB")
    end=g.LAST+1
    jobs,_=g.all_traces()
    expected=24*sum(max(0,hi+1-max(lo,start)) for lo,hi,_ in jobs)
    print(start,end,expected,flush=True)
    a,b=shared.launch(g.block(jobs),start,end,240,"pairgrid","paired")
    for record in (a,b):
        values=[sum(v[j] for v in record["summary"]) for j in range(7)]
        print(values,record["cpu"],record["cap"])
        if record["cap"] is None:
            assert values[0]==expected
    m.save("paired.json",dict(controls=c,start=start,end=end,expected=expected,A=a,B=b,
                              python=time.process_time()-t0))


if __name__=="__main__":
    main()
