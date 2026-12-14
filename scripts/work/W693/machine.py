"""Finite integer exponents. Return counts of residue covers and width failures."""
import csv
from collections import Counter
import random
import subprocess
import time
import common as c
import local
import prefix
import trial as t
import scatter

BIN=t.ROOT/'generated/work_W693/machine'


def send(proc,k,data,other,rows,dest,known=None):
    need,jobs=local.setup(k,data,other,rows,dest,37)
    header=[c.p.MOVES.index(k.move),len(need),37,int(known is not None),known or 0,*sorted(need)]
    lines=[' '.join(map(str,header))]
    for (period,count,payload),(_,wire) in zip(jobs,data):
        hits=[i for i,g in enumerate(wire) if g in wire[:i]]
        first=hits[0] if hits else len(wire)-1
        end=hits[6] if len(hits)>6 else len(wire)-1
        full=payload[:-1]
        for j in range(first+count,end):
            g=wire[j]
            level=wire[:j].count(g)
            n=c.order(rows[g]) if level else 1
            full.extend((g,level,n,*rows[g],*dest[g]))
        assert len(full)==166+(end-first)*169
        lines.append(' '.join(map(str,[period,count,end-first,*full,wire[end]])))
    proc.stdin.write('\n'.join(lines)+'\n')
    proc.stdin.flush()
    reply=proc.stdout.readline().strip()
    if known is not None:
        assert reply=='plant'
        return
    vals=list(map(int,reply.split()))
    assert len(vals)==15
    return vals


def controls(proc):
    rng=random.Random(693)
    n=0
    for move in c.p.MOVES:
        k=prefix.keys()[0]._replace(move=move)
        # Each supplied action has short known period. Exponent arithmetic is
        # exact even at the signed and unsigned boundaries.
        rows=[]
        for _ in t.I:
            row=list(t.I)
            a,b,h=rng.sample(range(1,83),3)
            row[a],row[b],row[h]=b,h,a
            rows.append(bytes(row))
        dest=list(map(scatter.inverse,rows))
        for exponent in (-2**31,-1,0,2,2**31-1,2**32-1):
            sites=rng.sample(range(1,83),37)
            d=bytes(rng.sample(range(83),83))
            data=[]
            for length in t.w675.LENS:
                pt=bytes(sites+rng.choices(sites,k=length-38))
                wire=c.literal(pt,d,move,rows,exponent%3,True)
                data.append((d,wire))
            alt=[(scatter.inverse(deck),w) for deck,w in data]
            send(proc,k,data,alt,rows,dest,exponent)
            n+=1
    return dict(toy_intervals=9*11*4,plants=n)


def run(proc):
    before=time.monotonic()
    checks=controls(proc)
    print(checks,flush=True)
    mid=time.monotonic()
    with (t.OUT/'common.csv').open() as f:
        pick={r['program'] for r in csv.DictReader(f) if r['status']=='cap'}
    packet,other,_=t.packet()
    totals=Counter()
    results=[]
    for k in prefix.keys():
        if k.tag() not in pick:
            continue
        (d,rows),(pos,inv)=prefix.preallocated(k)
        inputs=[(t.init_deck(d,k.init,w[:k.start]),w[k.start:]) for w in packet]
        alt=[]
        for w in other:
            initial=pos
            if k.init=='frame':
                initial=c.compose(c.shift(83,'swap',pos[w[k.start-1]]),pos)
            alt.append((initial,w[k.start:]))
        dest=[scatter.powered(q,0,k.direction=='inverse') for q in inv]
        vals=send(proc,k,inputs,alt,rows,dest)
        x,m,p,y,n,q=vals[9:]
        verdict='reject' if x==y==1 else ('cap' if -1 in (x,y) else 'open')
        results.append([k.tag(),verdict,*vals])
        totals[verdict]+=1
        totals['first_mask']+=m
        totals['longer']+=p
        print(k.tag(),verdict,vals[9:],flush=True)
    assert len(results)==len(pick)==16
    with (t.OUT/'machine.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['program','verdict',*t.NAMES,'forward','first','longer',
                         'reverse','first_reverse','longer_reverse'])
        writer.writerows(results)
    result=dict(checks=checks,counts=totals,seconds=dict(checks=mid-before,eyes=time.monotonic()-mid))
    t.save('machine.json',result)
    print(result)


if __name__=='__main__':
    with subprocess.Popen([str(BIN)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        try:
            run(proc)
        finally:
            proc.stdin.close()
    assert proc.returncode==0
