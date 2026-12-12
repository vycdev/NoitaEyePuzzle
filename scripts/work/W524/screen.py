"""Run from root with python3 -B scripts/work/W524/screen.py."""
import sys, csv, json, random, hashlib, time, math
from pathlib import Path
from collections import Counter
sys.path.insert(0,'scripts')
import corpus

out=Path('results/work/W524')
names='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
layout=json.loads(Path('results/rowlayout_1824_20261126/LAYOUT.json').read_text())['messages']
atlas=json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())['rows']
def seed(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W524|{arm}|{i}'.encode()).digest(),'big'))

def load():
    js=corpus.load()
    rows=iter(csv.reader(open('data/derived/trigrams.csv')))
    next(rows)
    bodies=[]; pairs=[]
    for n,L in zip(corpus.NAMES,[98,102,117,101,136,123,118,119,113]):
        m=js[n]
        t=corpus.triangles(m['rows'])
        assert t==m['trigrams']
        for d in t:
            assert next(rows)==[n,str(d['index']),str(d['row_pair']),d['type'],
                                  ''.join(map(str,d['digits'])),str(d['value'])]
        v=[d['value'] for d in t]
        assert v==m['values'] and v[1]==66 and len(v)==L+1
        assert all(a!=b for a,b in zip(v[1:],v[2:]))
        w=list(map(len,m['rows']))
        assert w==layout[n]['row_widths']
        ids=[]
        for j,r in enumerate(layout[n]['pairs']):
            start=len(ids)
            count,rem=divmod(sum(w[2*j:2*j+2]),3)
            assert not rem
            ids.extend([j]*count)
            assert r['full_interval']==[start,len(ids)]
            assert r['body_interval']==[max(0,start-1),len(ids)-1]
        assert ids==[d['row_pair'] for d in t]
        pairs.append(ids[1:]); bodies.append(v[1:])
    assert next(rows,None) is None
    return bodies,pairs

B,P=load()
V=sorted(set(sum(B,[])))
assert len(V)==83
A=[set() for _ in B]
for r in atlas:
    for p,(i,j) in zip(r['bodies'],r['coordinates']):
        assert 24<=i<j<=len(B[names.index(p)])
        A[names.index(p)].update(range(i,j))
assert len(atlas)==18 and sum(map(len,A))==363
seen=set()
F=[]
for b,a in zip(B,A):
    f=[]
    for i in range(1,len(b)):
        if i<24:
            edge=tuple(b[:i+1])
            if edge in seen: continue
            seen.add(edge)
        if i not in a: f.append(i)
    F.append(f)
H=[sum(p[i]==0 for i in f) for p,f in zip(P,F)]
X=[[b[i] for i in f] for b,f in zip(B,F)]
groups=[range(5),range(5,9)]
T=[Counter(v for i in g for v in X[i]) for g in groups]
E=[(sum(H[i] for i in g),sum(len(F[i])-H[i] for i in g)) for g in groups]
menu=[v for v in V if v!=66 and T[0][v]>=4]
target=max((v for v in menu if T[1][v]),key=lambda v:(min(t[v] for t in T),sum(t[v] for t in T),-v))
# Precompute forbidden fixed neighbors and contiguous free pairs.
checks=[]
for b,f in zip(B,F):
    checks.append(([(j,b[k]) for j,i in enumerate(f) for k in (i-1,i+1)
                    if 0<=k<len(b) and k not in f],
                   [j for j in range(1,len(f)) if f[j]==f[j-1]+1]))

def legal(i,x):
    seams,inside=checks[i]
    for j,v in seams:
        if x[j]==v: return False
    for j in inside:
        if x[j]==x[j-1]: return False
    return True

def draw(rng):
    packet=[]
    for i,y in enumerate(X):
        x=y.copy()
        while True:
            rng.shuffle(x)
            if legal(i,x): break
        packet.append(x)
    return packet

def insert(packet,rng,other,back=False):
    moves=[]
    for i,x in enumerate(packet):
        h=H[i]
        while True:
            choices=[]
            for j in range(h):
                if (x[j]!=other if back else x[j]==66): continue
                for k in range(h,len(x)):
                    if x[k]==other or (x[k]!=66 and x[j]!=other): continue
                    x[j],x[k]=x[k],x[j]
                    if legal(i,x):
                        choices.append((2*(not back and x[j]==66)+(x[k]==other),j,k))
                    x[j],x[k]=x[k],x[j]
            if not choices: break
            best=max(choices)[0]
            _,j,k=rng.choice([z for z in choices if z[0]==best])
            x[j],x[k]=x[k],x[j]
            moves.append((i,j,k))
    return moves

def ratio(k,v,a):
    h,l=E[k]
    return (2*a+1)*(l+1)/((2*(T[k][v]-a)+1)*(h+1))

def score(packet):
    c,d=[Counter(v for i in g for v in packet[i][:H[i]]) for g in groups]
    s=min(menu,key=lambda v:ratio(0,v,c[v]))
    u,w=ratio(0,66,c[66]),ratio(0,s,c[s])
    y,z=ratio(1,66,d[66]),ratio(1,s,d[s])
    return s,u,w,y,z,min(y,1/z)

def run(arm,i):
    rng=seed(arm,i)
    packet=X if arm=='eyes' else draw(rng)
    moves=insert(packet,rng,target if arm!='head' else None,arm=='back') if arm in ('both','head','back') else []
    assert all(legal(j,x) and sorted(x)==sorted(X[j]) for j,x in enumerate(packet))
    s,u,w,y,z,m=score(packet)
    null=Counter()
    for _ in range(1999):
        a,*_,r=score(draw(rng))
        null[a,r]+=1
    tail=sum(n for (a,r),n in null.items() if r>=m)
    ok=u>1 and w<1 and y>=3 and z<1
    return dict(case=i,moves=moves,select=s,ratios=[u,w,y,z],log_min=math.log(m),
                tail=tail,p=(1+tail)/2000,directions_and_size=ok,detect=ok and tail<=99,
                first=[[x[:h].count(v) for v in (66,target,s)] for x,h in zip(packet,H)],
                null=[[a,r,n] for (a,r),n in sorted(null.items())] if arm=='eyes' else None)

if __name__=='__main__':
    start=time.monotonic()
    counts={}
    for i,(b,f,p) in enumerate(zip(B,F,P)):
        counts[names[i]]={key:[[len(z),dict(Counter(z))] for z in
               ([b[j] for j in idx if p[j]==0],[b[j] for j in idx if p[j]])]
               for key,idx in [('body',range(len(b))),('payload',range(1,len(b))),('kept',f)]}
    meta=dict(counts=counts,V=V,F=F,H=H,E=E,T=T,menu=menu,target=target)
    (out/'counts.json').write_text(json.dumps(meta))
    print(H,E,menu,target,[(x.count(66),x[:h].count(66)) for x,h in zip(X,H)],flush=True)
    for arm in ['eyes','both','negative','head','back']:
        cases=[run(arm,i) for i in range(1 if arm=='eyes' else 24)]
        (out/(arm+'.json')).write_text(json.dumps(cases))
        print(arm,sum(r['detect'] for r in cases),str(cases[0])[:320],time.monotonic()-start,flush=True)
