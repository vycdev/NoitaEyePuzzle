"""Follow-up 2. Allow arbitrary common-prefix rows after enough card uses."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import permutations
from math import prod
from time import process_time
from types import SimpleNamespace
import sys
from core import (IDS, L, ROUTES, old, base, prepare, rng, clock, digits, historic, fmt,
                  invoke, save, digest)
from practice import real_size
from run import packets, read
from tiny import body

STAGES = {3:('OV','O+','O-'), 2:('ZV','Z+')}


def free(c,z,rule,level):
    a = digits(c,z,rule)
    b = historic(c,z,rule)
    freq = Counter()
    for t,g in enumerate(z[:-1],1):
        freq[g] += 1
        if freq[g]>=level:
            a[t] = c.A
        if z[:t].count(g)>=level:
            b[t] = c.A
    assert a==b
    return a


def feasible(c,ys,ks,first,pi,w=None):
    """Independent check by recursion on shared rank histories.

    Each branch starts where its prefix first differs. At a released node
    only one ordinary row can be used, including for all its children.
    """
    assert sorted(pi)==list(range(c.A)) and 0<=first<=c.A
    def visit(ps,t,prev):
        v = ks[ps[0]][t]
        assert all(ks[p][t]==v for p in ps)
        choices = [first] if t==0 else range(c.A) if v==c.A else [(pi[prev]+v)%c.A]
        by_rank = {}
        for p in ps:
            h = by_rank.setdefault(ys[p][t],[])
            if t+1<len(ys[p]):
                h.append(p)
        for row in choices:
            for y,children in by_rank.items():
                x = c.D[row][y]
                if x<0:
                    break
                if w is not None:
                    for p in ps:
                        if ys[p][t]!=y:
                            continue
                        j = t+c.frame
                        g = c.B[0] if j==1 else w[p][j-1]
                        deck = [h for h in c.B if h!=g]
                        assert deck[c.Q[row][c.C[x]]]==w[p][j]
                if children and not visit(children,t+1,x):
                    break
            else:
                return True
        return False
    return visit(list(range(len(ys))),0,-1)


def tests():
    t0 = process_time()
    start = clock()
    r = rng('relax')
    batch = []
    # Variable lengths, one panel a prefix of another, fork at or after a release.
    for i in range(1600):
        a = 2+i%3
        n = r.randrange(a+1,a*2+1)
        c = SimpleNamespace(A=a,B=list(range(n+1)),D=[
            r.sample(list(range(a))+[-1]*(n-a),n) for j in range(a+1)],
            tape=r.choices(range(a),k=16))
        y = r.choices(range(n),k=r.randrange(5,14))
        ys = [y]
        for j in range(r.randrange(1,6)):
            m = r.randint(0,len(y))
            ys.append(y[:m]+r.choices(range(n),k=r.randint(int(m==0),16-m)))
        level = 2+i%2
        rule = r.choice(STAGES[level])
        ks = [free(c,body(v,c.B),rule,level) for v in ys]
        ok = any(feasible(c,ys,ks,u,pi) for pi in permutations(range(a)) for u in range(a+1))
        batch.append(((fmt(f't{i}',c,ys,ks),.1,-1),c,ys,ks,None,ok))
    for tag,c,rule,w,ys,first,pi in real_size():
        for level in STAGES:
            use = ('O'+rule[1]) if level==3 else ('ZV' if rule[1]=='V' else 'Z+')
            ks = [free(c,z[c.frame:],use,level) for z in w]
            assert feasible(c,ys,ks,first,pi,w)
            data = fmt(tag+str(level),c,ys,ks,list(enumerate(pi)))
            batch.append(((data,.1,first),c,ys,ks,w,True))
    out = {'tiny':1600,'yes':sum(x[-1] for x in batch[:1600]),'paths':len(batch)-1600,
           'start':start,'release_cases':sum(any(c.A in v for v in ks) for _,c,ys,ks,w,ok in batch[:1600])}
    for route in ROUTES:
        decisions = invoke('free_'+route,[x[0] for x in batch])
        for (rec,wit),(_,c,ys,ks,w,ok) in zip(decisions,batch):
            assert rec['status']==('YES' if ok else 'NO'),(rec,ok)
            if wit:
                assert feasible(c,ys,ks,wit[0],wit[1:],w)
        out[route] = sum(rec['sec'] for rec,wit in decisions)
        assert out[route]<5
    out.update(end=clock(),python=process_time()-t0)
    print(out)
    save('free_tests',out)


def cases_for(group,levels):
    prior = read(group+'_inputs')
    cases = []
    for name,w,decks in packets(group):
        for cid in IDS:
            tag = f'{name}_{cid}'
            info = prior[tag]
            if 'failure' in info:
                continue
            c = L.Cell(cid,decks)
            ys = [base.index_seq(c.B,v[c.frame:],c.B[0] if c.frame==1 else v[2]) for v in w]
            weight = prod(n for t,nv,n in info['events'] if nv>1)
            for level in levels:
                for rule in STAGES[level]:
                    ks = [free(c,z[c.frame:],rule,level) for z in w]
                    # Require exact correspondence of the unrelaxed instance to the main input.
                    plain = [digits(c,z[c.frame:],rule) for z in w]
                    assert digest(fmt(tag,c,ys,plain).partition(' ')[2].encode())==info['sha'][rule]
                    label = f'{tag}_{level}_{rule}'
                    cases.append((weight,fmt(label,c,ys,ks),c,w,ys,ks))
    return sorted(cases,key=lambda case:case[0])


def solve(route,group,cases,cap):
    start = clock()
    total = 0.
    records = []
    assert cap>0
    for i,(weight,data,c,w,ys,ks) in enumerate(cases):
        limit = (cap-total)/(len(cases)-i)
        rec,wit = invoke('free_'+route,[(data,limit,-1)])[0]
        if wit:
            assert feasible(c,ys,ks,wit[0],wit[1:],w)
            rec['physical'] = True
        rec['sha'] = digest(data.partition(' ')[2].encode())
        rec['released'] = sum(z.count(c.A) for z in ks)
        total += rec['sec']
        records.append(rec)
        if group!='null' or (i+1)%40==0 or i+1==len(cases):
            print(clock(),route,group,i+1,rec['tag'],rec['status'],round(total,4),flush=True)
            save('free_'+group+'_'+route,
                 dict(start=start,end=clock(),cpu=total,cap=cap,records=records))
    assert total<=cap
    return records


def main():
    t = process_time()
    assert read('free_tests')['paths']==96
    assert all(r['status']=='NO' for rt in ROUTES for r in read('eyes_'+rt)['records'])
    left = {rt:1740-read('eyes_'+rt)['cpu'] for rt in ROUTES}
    with ThreadPoolExecutor(max_workers=2) as pool:
        for group,levels in [('null',(3,2)),('third',(3,)),('second',(2,))]:
            cases = cases_for('null' if group=='null' else 'eyes',levels)
            cap = {rt:(20 if group=='null' else min(550,left[rt]) if group=='third' else left[rt])
                   for rt in ROUTES}
            jobs = [pool.submit(solve,rt,group,cases,cap[rt]) for rt in ROUTES]
            a,b = [j.result() for j in jobs]
            for u,v in zip(a,b):
                assert u['tag']==v['tag'] and u['sha']==v['sha']
                assert u['status']==v['status'] or 'CAP' in (u['status'],v['status'])
            if group!='null':
                for rt in ROUTES:
                    left[rt] -= read('free_'+group+'_'+rt)['cpu']
    save('free_run',dict(python=process_time()-t,left=left))


if __name__=='__main__':
    prepare(real=sys.argv[1]!='tests')
    if sys.argv[1]=='tests':
        tests()
    else:
        main()
