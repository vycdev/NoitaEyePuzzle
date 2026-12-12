"""Standalone read-only receipt replay from CSV, including the follow-ups."""
import csv
from collections import defaultdict, Counter
import json
from pathlib import Path
from itertools import combinations
from time import perf_counter

ROOT=Path('results/work/W512')
STEP=tuple(map(int,'7 6 7 5 6 7 6 8 6 10 5 6 5 7 6 5 9'.split()))
MODES=[(1,1),(0,1),(2,1),(1,0),(1,2)]
count=Counter()


def load(name):
    return json.loads((ROOT/(name+'.json')).read_text())


def decode(leg,p,sites,events=None,side=0):
    alphabet=list(dict.fromkeys(leg))
    assert len(sites)==len(alphabet)==len(set(sites))
    assert set(sites)<=set(range(83))
    mapping=dict(zip(alphabet,sites))
    x=[]
    clock=p
    for i,c in enumerate(leg):
        displacement=sum(STEP[t%17] for t in range(p,clock))
        rank=(mapping[c]-displacement)%83
        assert alphabet[sites.index((rank+displacement)%83)]==c
        x.append(rank)
        clock+=MODES[events.get(i,0)][side] if events else 1
    return x


def inputs(legs,p,q,sites,events=None):
    k=len(set(legs[0]))
    assert len(sites)==2*k
    return decode(legs[0],p,sites[:k],events),decode(legs[1],q,sites[k:],events,1)


def diff(x,y):
    assert len(x)==len(y)
    return [i for i in range(len(x)) if x[i]!=y[i]]


def check_move(x,y,i,j):
    v=x.pop(i)
    assert v==y.pop(j) and x==y


def main():
    start=perf_counter()
    bodies=defaultdict(list)
    with open('data/derived/trigrams.csv') as f:
        for m,i,r,d,digits,value in list(csv.reader(f))[1:]:
            assert int(digits,5)==int(value)
            if int(i):
                bodies[m[0].upper()+m[-1]].append(int(value))
    atlas=json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())['rows']
    assert len(atlas)==len(load('prices'))==18
    timing,common,gaps,swaps,moves,shift=map(load,['timing','common','gaps','swaps','moves','shift'])
    for a,r in zip(atlas,load('prices')):
        pid=a['id']
        assert pid==r['id'] and a['bodies']==r['bodies']
        legs=[bodies[m][i:j] for m,(i,j) in zip(a['bodies'],a['coordinates'])]
        d=a['coordinates'][1][0]-a['coordinates'][0][0]
        for leg in legs:
            assert [list(dict.fromkeys(leg)).index(x) for x in leg]==a['core_signature']
        assert r['gap']==d and len(r['cells'])==17
        for p,c in enumerate(r['cells']):
            q=(p+d)%17
            assert (p,q)==(c['p'],c['q'])
            x,y=inputs(legs,p,q,c['X']+c['Y'])
            assert diff(x,y)==c['edits'] and len(c['edits'])==c['cost']
            # With one arbitrary residue per left class, count how
            # many distinct translated values are required on the right.
            off=[decode(leg,h,list(range(len(set(leg))))) for leg,h in zip(legs,[p,q])]
            bins=defaultdict(Counter)
            for i,v in enumerate(legs[0]):
                bins[v][(off[0][i]-off[1][i])%83]+=1
            assert len(x)-sum(max(t.values()) for t in bins.values())==c['cost']==c['bound']
            count['base']+=1
            for z in timing[pid][p].values():
                e={int(i):v for i,v in z['edits'].items()}
                x,y=inputs(legs,p,q,sum(z['sites'],[]),e)
                assert diff(x,y)==sorted(e)
                count['timing']+=1
            z=common[pid][p]
            if z and z['distance']:
                x,y=inputs(legs,p,q,z['sites'])
                check_move(x,y,z['u'],z['v'])
                count['common']+=1
            for variant in swaps[pid].values():
                t=variant[p]
                if 'witness' in t:
                    x,y=inputs(legs,p,q,t['witness'])
                    for i,j in t['swaps']:
                        y[i],y[j]=y[j],y[i]
                    assert set(diff(x,y))<={t['skip']}
                    count['exchange']+=1
            if pid in moves:
                t=moves[pid]['moving'][p]
                assert t[:3]==shift[pid]['answers'][1][p*17+q]
                check_move(*inputs(legs,p,q,t[3]),t[1],t[2])
                count['move']+=1
                if str(p) in moves[pid]['first']:
                    changes,sites=moves[pid]['first'][str(p)]
                    x,y=inputs(legs,p,q,sites)
                    mapping=dict(changes)
                    assert x==[y[mapping.get(i,i)] for i in range(len(x))]
                    count['double_exchange']+=1
        for key,z in gaps[pid]['tested_cells'].items():
            p,q=map(int,key.split(','))
            x,y=inputs(legs,p,q,z['witness'])
            i,j,skip=z['first']
            x.pop(i)
            y.pop(j)
            assert skip==-1 and x==y
            count['gap']+=1
        if pid in moves:
            assert shift[pid]['diagonal_counts']==[gaps[pid]['total'],gaps[pid]['internal']]
    quad=load('quartet')
    for row in quad['rows']:
        for name in ['minimax','minsum']:
            t=row[name]
            xs=[decode(bodies[m][i:i+28],(i+row['h'])%17,sites)
                for (m,i),sites in zip(quad['spans'],t['sites'])]
            assert [len(diff(x,t['template'])) for x in xs]==t['prices']
            assert [len(diff(x,y)) for x,y in combinations(xs,2)]==t['pairs']
            count['quartet']+=1
    sizes=[p.stat().st_size for p in ROOT.glob('*.json')]
    assert sum(sizes)<5*1024**2 and max(sizes)<1024**2
    print(count,len(sizes),max(sizes),sum(sizes),perf_counter()-start)


if __name__=='__main__':
    main()
