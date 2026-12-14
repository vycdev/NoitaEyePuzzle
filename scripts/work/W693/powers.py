"""Enumerate the cyclic subgroup at one repeated card. Counts only."""
import csv
from collections import Counter
import itertools as it
import math
import random
import subprocess
import time
import prefix as p
import trial as t
import scatter

BIN=t.ROOT/'generated/work_W693/powers'
MOVES=('swap','extract','cut')


def period(q):
    lengths=[]
    for i in range(len(q)):
        j=q[i]
        n=1
        while j!=i:
            j=q[j]
            n+=1
        lengths.append(n)
    return math.lcm(*lengths)


def request(proc,move,limit,mandatory,deck,pos,q,s,wire,once,twice,actions,control=-1):
    assert len(once)==len(twice)==len(wire)==len(actions)+1
    data=[len(q),len(wire),MOVES.index(move),limit,len(mandatory),control,
          *sorted(mandatory),*deck,*pos,*q,*s]
    for j,g in enumerate(wire):
        data.extend((g,once[j],twice[j]))
        if j<len(actions):
            a,b=actions[j]
            data.extend(a)
            data.extend(b)
    proc.stdin.write(' '.join(map(str,data))+'\n')
    proc.stdin.flush()
    n,compatible,events=map(int,proc.stdout.readline().split())
    assert period(q)==n
    assert (events==len(wire)*n if n<=1000000 else compatible==events==-1)
    return n,compatible,events


def controls(proc,rng):
    totals=Counter()
    for n in (5,83):
        for move in MOVES:
            choices=it.permutations(range(1,n)) if n==5 else (rng.sample(range(1,n),n-1) for _ in range(8))
            for tail in choices:
                d=bytes(rng.sample(range(n),n))
                q=bytes([0,*tail])
                inv=scatter.inverse(q)
                action=[bytes([0]+rng.sample(range(1,n),n-1)) for _ in range(2)]
                wire=bytes(d[1:4])
                def play(e):
                    perm=list(range(n))
                    a=q
                    while e:
                        if e%2:
                            perm=[a[x] for x in perm]
                        a=[a[x] for x in a]
                        e//=2
                    deck=[d[x] for x in perm]
                    ranks=[]
                    for i,g in enumerate(wire):
                        r=deck.index(g)
                        assert r
                        ranks.append(r)
                        if move=='swap':
                            deck[0],deck[r]=deck[r],deck[0]
                        elif move=='cut':
                            deck=deck[r:]+deck[:r]
                        else:
                            deck.insert(0,deck.pop(r))
                        if i<len(action):
                            deck=[deck[j] for j in action[i]]
                    return ranks
                order=period(q)
                for e in (0,order-1,1234567):
                    mandatory=set(play(e))
                    _,ok,_=request(proc,move,len(mandatory),mandatory,d,scatter.inverse(d),
                                     q,inv,wire,play(1),play(2),
                                     [(a,scatter.inverse(a)) for a in action],e)
                    assert ok>0
                    if n==5:
                        assert sum(set(play(v))<=mandatory for v in range(order))==ok
                    totals[str(n)]+=1
    return totals


def panel(k,w,v):
    a=k.start
    wire=w[a:]
    prior=[j for j,g in enumerate(wire) if g in wire[:j]]
    u=prior[0]
    end=prior[1]+1 if len(prior)>1 else len(wire)
    assert p.before_change(wire)==u+1
    g=wire[u]
    before,d=t.physical(k,w[:a],wire[:u],False)
    alt,pos=scatter.stream(k,v[:a],v[a:a+u],False)
    assert before==alt
    r=d.index(g)
    if k.move=='cut':
        moved=d[r:]+d[:r]
    elif k.move=='extract':
        moved=bytes([g])+d[:r]+d[r+1:]
    else:
        moved=bytearray(d)
        moved[r],moved[0]=moved[0],moved[r]
    positions=pos.translate(scatter.shift(k.move,pos[v[a+u]]).ljust(256,b'\xff'))
    assert moved==scatter.inverse(positions)
    (_,book),(_,send)=p.preallocated(k)
    def pair(h):
        return book[h],scatter.powered(send[h],0,k.direction=='inverse')
    sub=wire[u+1:end]
    assert len(sub)>0
    traces=[]
    for evo in ('static','square'):
        ranks=t.physical(k._replace(evolve=evo),w[:a],wire[:end],False)[0]
        traces.append(ranks[u+1:])
    return (set(before)|{r}, (moved,positions,*pair(g),sub,*traces,[pair(h) for h in sub[:-1]]),a+u,a+end-1)


def audit(proc):
    start=time.monotonic()
    checks=controls(proc,random.Random(693))
    print(checks,flush=True)
    mid=time.monotonic()
    a,b,_=t.packet()
    rows=[]
    stats=Counter()
    for k in p.keys():
        panels=[panel(k,w,v) for w,v in zip(a,b)]
        required=set.union(*(rec[0] for rec in panels))
        if len(required)>37:
            continue
        found=[]
        for i,(_,args,u,z) in enumerate(panels):
            n,c,events=request(proc,k.move,37,required,*args)
            rows.append([k.tag(),t.NAMES[i],u,z,len(required),n,c])
            found.append(c)
            stats['rejected_panels']+=c==0
            stats['caps']+=c<0
            if c>=0:
                stats['exponents']+=n
                stats['rank_checks']+=events
        stats['programs']+=1
        stats['packet_reject']+=0 in found
    assert stats['programs']==66
    with (t.OUT/'powers.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['program','panel','first_return_c','through_c','mandatory_width','period','compatible'])
        writer.writerows(rows)
    result=dict(checks=checks,counts=stats,seconds=dict(checks=mid-start,eyes=time.monotonic()-mid))
    print(result)
    t.save('powers.json',result)


if __name__=='__main__':
    with subprocess.Popen([str(BIN)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        try:
            audit(proc)
        finally:
            proc.stdin.close()
    assert proc.returncode==0
