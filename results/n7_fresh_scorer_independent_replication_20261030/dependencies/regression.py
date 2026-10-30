"""Historical regression plus coordinate-gauge binary pilots. Never writes old paths."""
import collections
import itertools
import json
import math
import time
from fractions import Fraction
from common import ROOT, REPO, canon, clock, load, save

def metrics(joint):
    total=sum(joint.values()); ps=collections.Counter(); os=collections.Counter()
    rows=collections.defaultdict(dict)
    for (p,o),c in joint.items(): ps[p]+=c; os[o]+=c; rows[o][p]=c
    def ent(vals):
        den=sum(vals)
        return -math.fsum(float(v/den)*math.log2(float(v/den)) for v in vals if v)
    hp=ent(list(ps.values())); ho=ent(list(os.values()))
    hj=ent(list(joint.values()))
    success=Fraction(sum(max(row.values()) for row in rows.values()))/total
    maxpost=max(max(row.values())/sum(row.values()) for row in rows.values())
    return dict(H_P=hp,H_O=ho,H_PO=hj,I=hp+ho-hj,
                Bayes=float(success),Bayes_rational=str(Fraction(success)),
                max_posterior=float(maxpost),support_P=len(ps),support_O=len(os),support_joint=len(joint))

def gauge_binary(n,length=4):
    # Every cycle/read/transposition tuple has exactly one representative with
    # S=(0 1 ... n-1),r0=0. Action on ordered readers is free; each orbit has n!.
    s=tuple((i+1)%n for i in range(n)); swaps=list(itertools.combinations(range(n),2))
    texts=sorted({canon((a,b,c,d,a,1-b,e,f))
                  for a,b,c,d,e,f in itertools.product(range(2),repeat=6)})
    qjoint=collections.Counter(); mjoint=collections.Counter(); keys=0
    for r1 in range(1,n):
        readers=(0,r1); domains=[]
        for a in range(2):
            domain=[]
            for x,y in swaps:
                u=list(s);u[x],u[y]=u[y],u[x]
                if all(u[r]!=readers[a] for r in readers):domain.append(tuple(u))
            domains.append(domain)
        for us in itertools.product(*domains):
            keys+=1
            for text in texts:
                sites=[]
                for body in (text[:4],text[4:]):
                    deck=list(range(n))
                    for a in body:
                        sites.append(deck[readers[a]])
                        deck=[deck[x] for x in us[a]]
                q=canon(sites);m=(1,)+tuple(int(q[t]==q[t+4]) for t in (2,3))
                qjoint[text,q]+=1;mjoint[text,m]+=1
    return keys,qjoint,mjoint

def main():
    clock('stage1_regression_before');t=time.monotonic()
    old=load('results/full_partition_information_bound_20261029/census.py','step181_census')
    factorized,es,mult,texts,ps,cube,_=old.make(5)
    summary=old.analyze(es,mult,ps,cube)
    historical=json.loads((REPO/'results/full_partition_information_bound_20261029/SUMMARY.json').read_text())
    assert json.loads(json.dumps(summary['observations']))==historical['observations']
    assert summary['extra_target_information_bits']==historical['extra_target_information_bits']
    save('REGRESSION.json',dict(status='PASS',same_code='181.make(5),181.analyze',
        keys=len(factorized),mass=sum(cube.values()),all_observation_cells_exact=True,
        plaintext_Q=summary['observations']['Q']['targets']['plaintext'],
        plaintext_M=summary['observations']['M']['targets']['plaintext'],
        extra=summary['extra_target_information_bits'],seconds=time.monotonic()-t))
    del cube,factorized,es,mult
    clock('stage1_regression_checkpoint')
    cells={}
    for n in (5,7):
        clock(f'binary_N{n}_before');t=time.monotonic()
        keys,qj,mj=gauge_binary(n)
        if n==5:
            for name,joint in [('Q',qj),('M',mj)]:
                expected={tuple(r['observation']):r for r in historical['observations'][name]['cells']}
                for (p,o),c in joint.items():
                    pid=ps.index(p)
                    assert c*math.factorial(5)*2==expected[o]['plaintext_numerators'].get(str(pid),expected[o]['plaintext_numerators'].get(pid))
        for name,joint in [('Q',qj),('M',mj)]:
            cell=f'binary_N{n}_{name}'
            rows=[[p,o,c] for (p,o),c in sorted(joint.items())]
            save(f'generated/{cell}.json',rows)
            cells[cell]=dict(N=n,model='181 binary auxiliary',length=4,keys_gauge=keys,
                keys_full=keys*math.factorial(n),orbit_mass=math.factorial(n),
                metrics=metrics(joint),seconds=time.monotonic()-t)
        clock(f'binary_N{n}_checkpoint')
    save('BINARY_EXACT.json',cells)
    print(json.dumps(cells))

if __name__=='__main__': main()
