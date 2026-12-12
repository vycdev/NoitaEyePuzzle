"""Independent primary replay and checks on the W530 receipts. No writes."""
import csv
import hashlib
import json
import random
import time
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

root=Path('results/work/W530')
def load(name):
    return json.loads((root/(name+'.json')).read_text())

def source():
    bodies={}
    physical=defaultdict(list)
    with open('data/derived/trigrams.csv') as table:
        for t in csv.DictReader(table):
            if t['index']=='0': continue
            n=t['message'][0].upper()+t['message'][-1]
            clock=int(t['index'])-1
            bodies.setdefault(n,[]).append(int(t['digits_base5'],5))
            physical[n,int(t['row_pair'])].append(clock)
    assert list(bodies)=='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
    assert sorted(set().union(*bodies.values()))==list(range(83))
    omit={(n,i) for n in bodies for i in range(24)}
    atlas=json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
    for r in atlas['rows']:
        for n,(a,b) in zip(r['bodies'],r['coordinates']):
            omit.update((n,i) for i in range(a,b))
    assert len(omit)==579 and sum(map(len,bodies.values()))==1027
    q={n:[i for i in range(len(w)) if (n,i) not in omit] for n,w in bodies.items()}
    end={n:[] for n in bodies}; groups=defaultdict(list)
    for (n,_),sites in physical.items():
        avail=[i for i in sites if (n,i) not in omit]
        mark=[i for i in sites[-2:] if (n,i) not in omit]
        end[n].extend(mark); groups[n].append((avail,len(mark)))
    return bodies,q,end,groups

X,Q,F,G=source()
train=list(X)[:5]; held=list(X)[5:]
def nominate(data):
    edges=Counter((data[n][i],data[n][j]) for n in train for i,j in zip(Q[n],Q[n][1:]) if j-i==1)
    out=Counter(); div=Counter()
    for (a,b),h in edges.items():
        out[a]+=h; div[a]+=1
    return sorted((a for a in out if out[a]>=4),key=lambda a:(Fraction(div[a],out[a]),-out[a],a))[:6]

def contrast(x,c,flags):
    dif=[]
    for n in held:
        vec=[int(t in c) for t in x[n]]
        h=sum(vec[i] for i in flags[n]); allhits=sum(vec[i] for i in Q[n])
        dif.append(Fraction(h,len(flags[n]))-Fraction(allhits-h,len(Q[n])-len(flags[n])))
    return sum(dif)/4,sum(v>0 for v in dif)

def legal_shuffle(n,r):
    free=Q[n]
    ids=free.copy()
    while True:
        for j in reversed(range(1,len(ids))):
            i=r.randrange(j+1)
            ids[j],ids[i]=ids[i],ids[j]
        w=X[n].copy()
        for a,b in zip(free,ids): w[a]=X[n][b]
        if all(w[i]!=w[i-1] for i in range(1,len(w))): return w

def replay():
    s=load('screen')
    eye=s['eye']; c=nominate(X)
    assert c==eye['selected']
    obs,k=contrast(X,c,F)
    assert float(obs)==eye['mean'] and k==eye['positive']
    for j,key in enumerate(('eye-N','eye-flags')):
        r=random.Random(int(hashlib.sha256(('W530|'+key+'|0').encode()).hexdigest(),16))
        hist=Counter()
        for _ in range(999):
            if j:
                f={n:[i for g,h in G[n] for i in r.sample(g,h)] for n in held}
                v=contrast(X,c,f)[0]
            else:
                y={n:legal_shuffle(n,r) for n in X}
                cls=nominate(y)
                assert len(cls)==6
                v=contrast(y,cls,F)[0]
            hist[v]+=1
        assert {str(v*4*s['scale']):h for v,h in hist.items()}==eye['distributions'][j]
        assert (1+sum(h for v,h in hist.items() if v>=obs))/1000==eye['p'][j]
    print('Replayed both primary histograms',obs,k,eye['p'])
    for row in s['cases']:
        for name in ('positive','negative'):
            t=row[name]
            assert t['call']==(t['positive']>=3 and max(t['p'])<=.05 and min(t['p'])<=.025)
    print('C', [sum(t[name]['call'] for t in s['cases']) for name in ('positive','negative')])

def summary():
    cases=load('inventory_0')['cases']+load('inventory_1')['cases']
    assert len(cases)==512
    print('Recovery',Counter(len(set(c)&set(a)) for c,a,*_ in cases))
    print('Coverage',Counter(sum(h>0 for h in cov) for _,_,cov,_,_ in cases))
    for j,d in enumerate([1,4,8,16]):
        observed=[t[4][j] for t in cases]
        for pos,oracle,n,f,b in observed:
            assert b==int(pos>=3 and min(n,f)<=25 and max(n,f)<=50)
        print(d,sum(o>=3 for _,o,*_ in observed),sum(p>=3 for p,*_ in observed),sum(t[-1] for t in observed))
    for family in ('folds','maximum'):
        records=[load(family+'_'+str(i%2))[str(i)] for i in range(24)]
        for label in ('positive','negative','uniform') if family=='folds' else ('positive','negative'):
            print(family,label,sum(t[label]['call'] for t in records))
    files='screen reach sensitivity joint influence folds_eye folds_0 folds_1 maximum_0 maximum_1 inventory_0 inventory_1'.split()
    sizes=[(root/(k+'.json')).stat().st_size for k in files]
    assert sum(sizes)<5*2**20 and max(sizes)<2**20
    print(len(sizes),sum(sizes),max(sizes))

if __name__=='__main__':
    start=time.monotonic()
    replay()
    summary()
    print(time.monotonic()-start)
