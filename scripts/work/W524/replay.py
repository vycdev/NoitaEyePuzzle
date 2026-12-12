"""Independent row and randomization audit, using raw physical rows."""
import json, random, hashlib, math, time, csv
from collections import Counter
from fractions import Fraction
from pathlib import Path
from functools import lru_cache

out=Path('results/work/W524')
names='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
js=json.load(open('data/derived/messages.json'))['messages']
csvrows=iter(csv.DictReader(open('data/derived/trigrams.csv')))
bodies=[]; cuts=[]
for p in names:
    name=('east' if p[0]=='E' else 'west')+p[1]
    rows=js[name]['rows']
    values=[]
    for j,(top,bottom) in enumerate(zip(rows[::2],rows[1::2])):
        for z in range(len(top)//3*2+int(len(top)%3!=0)):
            c=3*(z//2)
            digits=[bottom[c+2],bottom[c+1],top[c+2]] if z%2 else [top[c],top[c+1],bottom[c]]
            v=int(''.join(map(str,digits)),5)
            rec=next(csvrows)
            assert rec['message']==name and int(rec['index'])==len(values)
            assert int(rec['value'])==v and int(rec['row_pair'])==j
            values.append(v)
        if not j: cuts.append(len(values)-1)
    bodies.append(values[1:])
assert next(csvrows,None) is None
def common(x,y):
    return next(i for i,(u,v) in enumerate(zip(x,y)) if u!=v)
starts=[max([1]+[common(b,a) for a in bodies[:i]]) for i,b in enumerate(bodies)]
spans=json.load(open('results/eye_passage_context_atlas_20261029/ATLAS.json'))['rows']
def keep(i,j):
    return not any(p==names[i] and lo<=j<hi for s in spans
                   for p,(lo,hi) in zip(s['bodies'],s['coordinates']))
def design(begin,mask):
    return [[j for j in range(begin[i],len(b)) if not mask or keep(i,j)] for i,b in enumerate(bodies)]
D=design(starts,True)
def totals(d,panels,packet=bodies):
    a=Counter(); b=Counter()
    for i in panels:
        for j in d[i]:
            (a if j<cuts[i] else b)[packet[i][j]]+=1
    return a,b

def random_stream(arm,i):
    digest=hashlib.sha256(('W524|%s|%d'%(arm,i)).encode()).hexdigest()
    return random.Random(int(digest,16))

def packet(r):
    ans=[]
    for d,orig in zip(D,bodies):
        b=orig.copy()
        while True:
            for n in range(len(d),1,-1):
                k=n
                while k>=n: k=r.getrandbits(n.bit_length())
                a,c=d[k],d[n-1]
                b[a],b[c]=b[c],b[a]
            if all(x!=y for x,y in zip(b,b[1:])): break
        ans.append(b)
    return ans
G=[range(5),range(5,9)]
AB=[totals(D,g) for g in G]
counts=[a+b for a,b in AB]
expo=[tuple(sum(t.values()) for t in pair) for pair in AB]
candidates=sorted(v for v,n in counts[0].items() if v!=66 and n>=4)
@lru_cache(None)
def rate(g,v,k):
    n,m=expo[g]
    return (Fraction(2*k+1,2*n+2)/Fraction(2*(counts[g][v]-k)+1,2*m+2))
def score(b):
    def front(g):
        return Counter(b[i][j] for i in g for j in D[i] if j<cuts[i])
    tr,te=map(front,G)
    s=min(candidates,key=lambda v:rate(0,v,tr[v]))
    u,w,y,z=[rate(g,v,t[v]) for g,t in enumerate((tr,te)) for v in [66,s]]
    return s,[u,w,y,z],min(y,1/z)
def review(arm,ref):
    cases=json.load(open(out/(arm+'.json')))
    changed=[]; decisions=[]; recovered=0
    for case in cases:
        r=random_stream(arm,case['case'])
        b=packet(r)
        for i,j,k in case['moves']:
            x,y=D[i][j],D[i][k]
            assert x<cuts[i]<=y
            assert b[i][x]!=66 and (b[i][y]==66 or arm in ('both','back') and b[i][x]==60)
            b[i][x],b[i][y]=b[i][y],b[i][x]
            assert all(a!=c for a,c in zip(b[i],b[i][1:]))
        s,rs,q=score(b)
        recovered+=s==60
        assert s==case['select'] and list(map(float,rs))==case['ratios']
        u,w,y,z=rs
        passed=u>1>w and y>=3 and z<1
        assert passed==case['directions_and_size']
        assert case['detect']==(passed and case['tail']<100)
        p=(1+sum(n for v,n in ref.items() if v>=q))/20000
        decisions.append([s,float(q),p,passed])
        if (passed and p<=.05)!=case['detect']: changed.append(case['case'])
    return dict(changed=changed,decisions=decisions,recovered=recovered)

if __name__=='__main__':
    start=time.monotonic()
    meta=json.load(open(out/'counts.json'))
    assert meta['F']==D and meta['menu']==candidates
    for label,d in [('body',design([0]*9,False)),('payload',design([1]*9,False)),('kept',D)]:
        for i,p in enumerate(names):
            for vals,(n,hist) in zip(totals(d,[i]),meta['counts'][p][label]):
                assert sum(vals.values())==n and vals=={int(k):v for k,v in hist.items()}
    s,rs,q=score(bodies)
    eye=json.load(open(out/'eyes.json'))[0]
    assert s==eye['select'] and list(map(float,rs))==eye['ratios']
    r=random_stream('eyes',0)
    hist=Counter()
    for _ in range(1999):
        a,_,v=score(packet(r))
        hist[a,v]+=1
    assert len(hist)==len(eye['null'])
    for ((a,v),n),(aa,vv,nn) in zip(sorted(hist.items()),eye['null']):
        assert (a,n)==(aa,nn) and math.isclose(float(v),vv,rel_tol=1e-15)
    assert sum(n for (_,v),n in hist.items() if v>=q)==eye['tail']
    print('exact replay',s,rs,q,starts,cuts,flush=True)
    r=random_stream('reference',0)
    ref=Counter(score(packet(r))[2] for _ in range(19999))
    result=dict(starts=starts,cuts=cuts,primary_tail=eye['tail'],
                reference_tail=sum(n for v,n in ref.items() if v>=q),
                law={str(v):n for v,n in sorted(ref.items())})
    for arm in ['both','negative','head','back']:
        result[arm]=review(arm,ref)
        print(arm,result[arm]['changed'],result[arm]['recovered'])
    print(time.monotonic()-start)
    (out/'replay.json').write_text(json.dumps(result))
