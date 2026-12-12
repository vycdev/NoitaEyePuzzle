"""Run from repo root with python3 -B scripts/work/W538/screen.py."""
from collections import Counter
import csv, hashlib, itertools, json, random, re, sys, time
from pathlib import Path
sys.path.append('scripts/work/W532')
import prepare

OUT=Path('results/work/W538')
NAMES=prepare.names
PH=['NOITA ON TÄYNNÄ SALAISUUKSIA','ONKO KAIKKI SALAISUUDET JO PALJASTETTU']
def rng(arm,k):
    return random.Random(int.from_bytes(hashlib.sha256(f'W538|{arm}|{k}'.encode()).digest(),'big'))

def tags(s,t):
    words=s.split()
    letters=''.join(words)
    out=[]
    for word in words:
        for i,c in enumerate(word):
            j=len(out)
            out.append((c,i==0 if t=='I' else ('start' if not j else letters[j-1] in 'AEIOUYÄÖ')))
    alt=[(c, i==0 or s[i-1]==' ') for i,c in enumerate(s) if c!=' '] if t=='I' else list(zip(letters,['start']+[x in 'AEIOUYÄÖ' for x in letters[:-1]]))
    assert alt==out
    return out

def data():
    chart,seqs=prepare.eyes()
    r=json.loads(Path('results/rowlayout_1824_20261126/LAYOUT.json').read_text())['messages']
    ms=prepare.corpus.load()
    ends=[]
    for name,p in zip(prepare.corpus.NAMES,seqs):
        v=r[name]
        w=list(map(len,ms[name]['rows']))
        assert w==v['row_widths']
        full=[]
        a=0
        for j,pair in enumerate(v['pairs']):
            u=w[2*j:2*j+2]
            b=a+sum(u)//3
            assert pair['full_interval']==[a,b] and pair['body_interval']==[max(0,a-1),b-1]
            if u==[39,39]: full.append(b-1)
            a=b
        assert a==len(p)+2
        ends.append(dict(last=a-1,full=full[-2],physical=v['pairs'][-2]['body_interval'][1]))
    return chart.index(66),seqs,ends

def shuffle(p,h,g):
    q=p.copy()
    while True:
        g.shuffle(q)
        if prepare.legal(q,h):return q

def packet(seqs,h,k):
    g=rng('N1',k)
    return [shuffle(p,h,g) for p in seqs]

def canon(x):
    d={}
    return [d.setdefault(c,i) for i,c in enumerate(x)]

def conflict(x,y):
    assert len(x)==len(y)
    pair=next(((i,j) for j in range(len(x)) for i in range(j) if (x[i]==x[j])!=(y[i]==y[j])),None)
    a,b=canon(x),canon(y)
    j=next((k for k in range(len(x)) if a[k]!=b[k]),None)
    assert pair==(None if j is None else (min(a[j],b[j]),j))
    return pair

def spans(n,m,e):
    if e-m<1+n:return None
    return list(range(1,1+n))+list(range(e-m,e))

def controls(h):
    stats=Counter()
    for t,k in itertools.product('VI',range(24)):
        g=rng(t,k)
        s=PH if t=='V' else [re.sub(r'(.)\1',r'\1',w) for w in PH]
        x,z=[tags(w,t) for w in s[::1-2*(k%2)]]
        a=x+z
        n=len(x)
        assert not spans(n,len(z),len(a))
        width=[0,1,39][k//2%3]
        ix=spans(n,len(z),1+len(a)+width)
        ranks=g.sample([r for r in range(83) if r!=h],len(a)+2)
        y=[ranks[i] for i in canon(a)]
        def legal(v):
            body=[h]+v[:n]+[ranks[-1-j%2] for j in range(width)]+v[n:]
            return prepare.legal(body[1:],h) and [body[i] for i in ix]==v
        assert legal(y) and conflict(a,y) is None
        stats[t+' positive']+=1
        for kind in ['split','merge','cross']:
            for j in range(n,len(a)):
                v=y.copy()
                if kind=='cross':
                    if a[j] not in x:continue
                    for i in range(n,len(a)):
                        if a[i]==a[j]:v[i]=h
                elif kind=='split':
                    if a[j] not in a[:j]:continue
                    v[j]=h
                else:
                    if a[j] in a[:j]:continue
                    v[j]=y[0]
                if legal(v):
                    assert conflict(a,v)
                    if kind=='cross': assert conflict(z,v[n:]) is None
                    stats[t+' '+kind]+=1
                    break
            else:raise AssertionError
    return stats

def run():
    start=time.perf_counter()
    h,seqs,ends=data()
    checks=controls(h)
    rows=[]
    arms=[]
    patterns={}
    for t in 'VI':
        a,b=[tags(s,t) for s in PH]
        cross=[(i,j) for i in range(len(a)) for j in range(len(b)) if a[i]==b[j]]
        stem=[s.replace(' ','').index('SALAISUU') for s in PH]
        patterns[t]=dict(cross=cross,stem=stem,shared=len(set(a)&set(b)),
            stem_equal=[d for d in range(8) if a[stem[0]+d]==b[stem[1]+d]],
            doubles=[[i for i in range(1,len(x)) if x[i]==x[i-1]] for x in (a,b)])
        assert all(bool(d)==(t=='I') for d in patterns[t]['doubles'])
        for order,(x,z) in zip(['AB','BA'],[(a,b),(b,a)]):
            for i,(p,end) in enumerate(zip(seqs,ends)):
                for label,e in end.items():
                    ix=spans(len(x),len(z),e)
                    row=dict(panel=NAMES[i],order=order,tag=t,end=label,left=[1,1+len(x)],right=[e-len(z),e])
                    rows.append(row)
                    if not ix:
                        row.update(status='overlap')
                        continue
                    arms.append((i,order,label,x+z,ix))
                    y=[p[j-1] for j in ix]
                    c=conflict(x+z,y)
                    l=conflict(x,y[:len(x)])
                    r=conflict(z,y[len(x):])
                    row.update(status='fail' if c else 'hit',left_fail=l,right_fail=r,joint_fail=c,
                               clocks=[ix[j] for j in c] if c else None,
                               ranks=[y[j] for j in c] if c else None,
                               cross_equal=sum(y[u]==y[len(x)+v] for u in range(len(x)) for v in range(len(z)) if x[u]==z[v]))
    def counts(ps):
        hits={(i,o,l) for i,o,l,x,ix in arms if not conflict(x,[ps[i][j-1] for j in ix])}
        return [len({i for i,o,l in hits if o==order and l in ('last',end)}) for order in ['AB','BA'] for end in ['full','physical']]
    obs=counts(seqs)
    null=Counter(tuple(counts(packet(seqs,h,k))) for k in range(1,1000))
    tails=[(1+sum(v for r,v in null.items() if r[i]>=s))/1000 for i,s in enumerate(obs)]
    result=dict(controls=checks,patterns=patterns,ends=ends,obs=obs,null={str(k):v for k,v in null.items()},tails=tails)
    print(result)
    print(Counter((r['tag'],r['order'],r['status']) for r in rows))
    for f in ['left_fail','right_fail','cross_equal']:
        print(f,Counter((r['tag'],r['order'],str(r[f])) for r in rows if f in r))
    result.update(seconds=time.perf_counter()-start,rows=rows)
    (OUT/'screen.json').write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
    print(result['seconds'])
if __name__=='__main__':run()
