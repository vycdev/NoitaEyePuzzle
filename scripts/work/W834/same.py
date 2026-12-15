"""One word at both slots and at the clock, arbitrary residues."""
from time import process_time, monotonic
from itertools import product
from contextlib import contextmanager
from collections import Counter
import json
import subprocess
import sys
from model834 import Packet, cell, compare, prepare, save, OUT, GEN, P, rng, init
from graph import bits
from slots import synthetic

@contextmanager
def process():
    with subprocess.Popen([str(GEN/'word')], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True) as p:
        try:
            yield p
        finally:
            p.stdin.close()
            assert p.wait() == 0


def solve(p,m,n,left,right,sec,limit):
    assert left == {tuple(sorted(e)):bits(s) for e,s in right.items()}
    if not all(left.values()):
        return dict(status='edge',empty=sum(not z for z in left.values())),None
    lines = [f'{m} {n} {len(left)} {limit} {sec}']
    for data in (left,right):
        for terms,mask in data.items():
            t = ' '.join(f'{i} {w}' for i,w in terms)
            lines.append(f'{len(terms)} {mask if data is left else bits(mask)} {t}')
    p.stdin.write('\n'.join(lines)+'\n')
    p.stdin.flush()
    st,splits,nodes,checked,used,*xs = p.stdout.readline().split()
    z = dict(status={'-1':'cap','0':'no','1':'yes'}[st],splits=int(splits),
             nodes=int(nodes),replay=int(checked),cpu=float(used))
    if st!='1':
        return z,None
    w = list(map(int,xs))
    assert len(w)==n and all(0<=x<m for x in w)
    assert all(sum(w[i]*a for i,a in terms) % m in s for terms,s in right.items())
    return z,w


def key(i,j,t,e,m):
    weights = Counter([i,t])
    weights[j] += e
    return tuple(sorted((k,u%m) for k,u in weights.items() if u%m))


def reverse_key(i,j,t,e,m):
    # Explicit cases, independent of Counter. Descending order.
    if i==j==t:
        return ((i,2+e),)
    if i==j or j==t:
        other = t if i==j else i
        return tuple(sorted([(other,1)]+([(j,2)] if e>0 else []),reverse=True))
    if i==t:
        return tuple(sorted([(i,2),(j,e%m)],reverse=True))
    return tuple(sorted([(i,1),(j,e%m),(t,1)],reverse=True))


def trial(p,d,n,e,sec,limit=2000000):
    m = d.c.A
    left,right = {},{}
    idx = {x:i%n for i,x in enumerate(d.c.B)}
    for _,t,(g,h),z in d.raw:
        a = key(idx[g],idx[h],t%n,e,m)
        left[a] = left.get(a,(1<<m)-1)&z
    groups = {g:k for k in range(n) for g in d.B[k::n]}
    for (panel,t),((g,h),s) in d.rev.items():
        w = d.wires[panel]
        col = d.c.frame+t
        prev = w[col-2] if t>1 else init(d.c,w)
        assert (g,h)==(w[col-1],prev)
        b = reverse_key(groups[g],groups[h],t-(t//n)*n,e,m)
        right.setdefault(b,set(range(m))).intersection_update(s)
    z,w = solve(p,m,n,left,right,sec,limit)
    if w is not None:
        H = {(g,h):(w[idx[g]]+e*w[idx[h]])%m for _,_,(g,h),_ in d.raw}
        d.physical(min(d.reset),w,H,n)
    return z


def controls(p):
    r = rng('same')
    tally = Counter()
    for m in (4,6,9,10,27,30):
        for n in (1,2,3):
            # Tiny truth masks per equation, including repeated positions.
            terms = {}
            for i,j,t,e in product(range(n),range(n),range(n),(1,-1)):
                a = key(i,j,t,e,m)
                b = reverse_key(i,j,t,e,m)
                assert a==tuple(sorted(b))
                if a in terms:
                    continue
                truth = [0]*m
                for pos,w in enumerate(product(range(m),repeat=n)):
                    total = (w[i]+e*w[j]+w[t])%m
                    assert sum(w[x]*k for x,k in a)%m == total
                    truth[total] |= 1<<pos
                terms[a] = truth
            for _ in range(120):
                goal = -1
                left,right = {},{}
                for a in r.sample(list(terms),r.randint(1,len(terms))):
                    b = tuple(reversed(a))
                    s = set(r.sample(range(m),r.randint(1,m-1)))
                    left[a],right[b] = bits(s),s
                    goal &= sum(terms[a][x] for x in s)
                z,w = solve(p,m,n,left,right,1,2000000)
                assert z['status']!='cap' and (w is not None)==bool(goal)
                tally[z['status']]+=1
                tally['split_no']+=bool(z['status']=='no' and z['splits'])
    rows = []
    for cid in range(48):
        n = [3,7,12,16,24,27,30,40,52,60,74,83][cid//4]
        d = synthetic(cid,n,n,tag='same',single=True)
        z = trial(p,d,n,(-1)**(cid//2),0.25)
        assert z['status'] in ('yes','cap')
        rows.append([cid,n,z])
    print(tally,Counter(z['status'] for _,_,z in rows),flush=True)
    return dict(toy=tally,plants=rows)


def run(p,eyes):
    base = process_time()
    w,_ = prepare(True)
    old = json.loads((OUT/'main.json').read_text())
    admitted = {(tag,cid) for tag,cid,_ in old['comparisons']}
    admitted.update(('eyes',cid) for cid in P.IDS)
    covered = set()
    for suffix in ('eyes','compare'):
        for row in json.loads((OUT/('slots_'+suffix+'.json')).read_text())['rows']:
            tag,cid,n = row[:3]
            status = row[3]['status'] if suffix=='eyes' else row[3]
            if isinstance(n,int) and status in ('edge','cycle','no'):
                covered.add((tag,cid,n))
    rows,summary = [],Counter()
    native=0
    budget = 480 if eyes else 120
    for tag,wires,perm in compare(w):
        if (tag=='eyes')!=eyes:
            continue
        jobs = {cid:Packet(cell(cid,perm),wires,perm) for cid in range(48) if (tag,cid) in admitted}
        for n in range(2,84 if eyes else 28):
            for cid,d in jobs.items():
                limit = 2000000
                for sign in (1,-1):
                    rem = budget-(process_time()-base+native)
                    if (tag,cid,n) in covered:
                        z=dict(status='prior')
                    elif rem<1:
                        z=dict(status='skipped')
                    else:
                        sec = min(rem-0.5, (1.5 if n<=27 else 0.4) if eyes else 0.1)
                        z=trial(p,d,n,sign,sec,limit)
                        limit-=z.get('splits',0)
                    native+=z.get('cpu',0)
                    summary[z['status']]+=1
                    rows.append([tag,cid,n,sign,z] if eyes else [tag,cid,n,sign,z['status'],z.get('nodes',0)])
            if eyes and (n%5==0 or n in (27,83)):
                print(n,summary,round(native+process_time()-base,2),flush=True)
        if not eyes:
            print(tag,summary,round(native+process_time()-base,2),flush=True)
    return dict(cpu=process_time()-base+native,rows=rows,summary=summary)


if __name__=='__main__':
    mode = sys.argv[1]
    wall = monotonic()
    with process() as p:
        if mode=='controls':
            prepare()
            data=controls(p)
        else:
            data=run(p,mode=='eyes')
    save('same_'+mode,dict(wall=monotonic()-wall,**data))
