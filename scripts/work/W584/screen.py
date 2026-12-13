"""Run from repository root with python3 -B scripts/work/W584/screen.py."""
import csv, hashlib, json, random, sys, time
from pathlib import Path
from collections import Counter
from itertools import groupby
from fractions import Fraction
from statistics import mean, pstdev
sys.path.insert(0,'scripts')
import corpus

OUT = Path('results/work/W584')
names = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
atlas = json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
data = corpus.load()
with open('data/derived/trigrams.csv') as f:
    csvrows = list(csv.DictReader(f))
assert len(csvrows)==1036 and len(atlas['rows'])==18
values = sorted({x for m in data.values() for x in m['values'][1:]})
assert len(values)==83 and values.index(66)==66
digits = ['%d%d%d'%(x//25,x//5%5,x%5) for x in values]
eye, free, bands, segments, windows = [], [], [], [], []
for k,(name,short,n) in enumerate(zip(corpus.NAMES,names,[98,102,117,101,136,123,118,119,113])):
    m=data[name]
    ts=corpus.triangles(m['rows'])
    assert ts==m['trigrams'] and m['values']==[t['value'] for t in ts]
    # Consume the rendered streams in alternating chunks of widths 2/1 and 1/2.
    rows=m['rendered_stream'].split('5')
    assert rows.pop()=='' and len(rows)%2==0
    check=[]
    for j in range(0,len(rows),2):
        a,b=rows[j:j+2]
        while a or b:
            check.append((j//2,'up',a[:2]+b[:1]))
            a,b=a[2:],b[1:]
            if a or b:
                check.append((j//2,'down',b[1::-1]+a[:1]))
                a,b=a[1:],b[2:]
    csvbody=[r for r in csvrows if r['message']==name]
    assert len(ts)==len(check)==len(csvbody)==n+1
    for i,((row,d,s),t,r) in enumerate(zip(check,ts,csvbody)):
        assert len(s)==3 and (row,d,s)==(t['row_pair'],t['type'],''.join(map(str,t['digits'])))
        assert (i,row,d,s,int(s,5))==(int(r['index']),int(r['row_pair']),r['type'],r['digits_base5'],int(r['value']))
    x=[values.index(t['value']) for t in ts[1:]]
    assert x[0]==66 and all(a!=b for a,b in zip(x,x[1:]))
    eye.append(x)
    band=[row for row,d,s in check[1:]]
    bands.append(band)
    blocked=set()
    for pair in atlas['rows']:
        for label,(a,b) in zip(pair['bodies'],pair['coordinates']):
            if label==short:
                assert 0<=a<b<=n
                blocked.update(range(a,b))
    assert len(blocked)==atlas['overlap']['unique_endpoint_coverage'][short]
    f=sorted(set(range(24,n))-blocked)
    free.append(f)
    seg=[]
    for _,g in groupby(enumerate(f),lambda p:p[1]-p[0]):
        ids=[i for _,i in g]
        seg.append((ids[0],ids[-1]+1))
    segments.append(seg)
    windows.append([(i,int(band[i]!=band[i+2])) for a,b in seg for i in range(a,b-2)])
assert sum(len(set(b))-1 for b in bands)==34

def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W584|{arm}|{i}'.encode()).digest(),'big'))

def validate(packet):
    for x,y,f in zip(eye,packet,free):
        assert Counter(x)==Counter(y) and all(a!=b for a,b in zip(y,y[1:]))
        assert all(x[i]==y[i] for i in set(range(len(x)))-set(f))

def shuffle(g):
    out=[]
    for x,f in zip(eye,free):
        y=x.copy()
        p=[x[i] for i in f]
        while True:
            g.shuffle(p)
            for i,v in zip(f,p):
                y[i]=v
            if all(a!=b for a,b in zip(y,y[1:])):
                break
        out.append(y)
    return out

def order(g):
    ranks=list(range(83))
    ranks.remove(66)
    g.shuffle(ranks)
    ranks.insert(66,66)
    return ranks

def plant(packet):
    ok=bad=0
    for x,segs in zip(packet,segments):
        for a,b in segs:
            t=sorted(x[a:b])
            y=x.copy()
            y[a:b]=[t[i//2 if i%2==0 else -1-i//2] for i in range(b-a)]
            if all(u!=v for u,v in zip(y,y[1:])):
                x[:]=y
                ok+=1
            else:
                bad+=1
    return [ok,bad]

def tally(packet,ws=windows):
    counts=[]
    for x,w in zip(packet,ws):
        c=[[0,0],[0,0]]
        for i,j in w:
            a,b,d=x[i:i+3]
            if a!=d:
                c[j][0]+=int(b>max(a,d) or b<min(a,d))
                c[j][1]+=1
        counts.append(c)
    return counts

def ratio(c):
    return tuple(sum(u[h] for r in c for u in r) for h in range(2))

def replay(packet,ranks=range(83)):
    ans=[]
    for x,f,band in zip(packet,free,bands):
        raw=[digits[ranks[t]] for t in x]
        signs=[(b>a)-(b<a) for a,b in zip(raw,raw[1:])]
        c=[[0,0],[0,0]]
        mask=set(f)
        for i in range(1,len(x)-1):
            if not {i-1,i,i+1}<=mask or len(set(raw[i-1:i+2]))<3:
                continue
            j=int(len(set(band[i-1:i+2]))>1)
            c[j][1]+=1
            c[j][0]+=signs[i-1]*signs[i]<0
        ans.append(c)
    return ans

def check(packet):
    validate(packet)
    t=tally(packet)
    assert t==replay(packet)
    rw=[[(len(x)-3-i,j) for i,j in w] for x,w in zip(packet,windows)]
    assert t==tally([x[::-1] for x in packet],rw)
    for s in (-1,1):
        assert t==tally([[s*(a+1)**3 for a in x] for x in packet])
    return t

def trial(packet,tag,n):
    t=check(packet)
    obs=ratio(t)
    out=dict(counts=t,total=obs)
    hits=[]
    for arm in ['N','R']:
        null=[]
        for i in range(n):
            g=rng(tag+'-'+arm,i)
            if arm=='N':
                y=shuffle(g)
                r=range(83)
                q=y
            else:
                r=order(g)
                y=[[r[v] for v in x] for x in packet]
                q=packet
            z=tally(y)
            if tag=='eye' or i==0:
                assert z==replay(q,r)
                if arm=='N':
                    validate(y)
            null.append(ratio(z))
        a,b=obs
        h=sum(u*b>=v*a for u,v in null)
        assert h==sum(Fraction(u,v)>=Fraction(a,b) for u,v in null)
        hits.append((h+1)/(n+1))
        vals=sorted(u/v for u,v in null)
        out[arm]=dict(ge=h,p=hits[-1],mean=mean(vals),sd=pstdev(vals),
                      central=[vals[int(p*n)] for p in (.025,.975)])
        if tag=='eye':
            (OUT/(arm+'.json')).write_text(json.dumps(null))
    lo,hi=sorted(hits)
    out['hit']=lo<=.025 and hi<=.05
    return out

if __name__=='__main__':
    start=time.monotonic()
    report=dict(segments=segments)
    for arm in ('neg','pos'):
        cases=[]
        for i in range(24):
            packet=shuffle(rng(arm,i))
            changes=plant(packet) if arm=='pos' else None
            result=trial(packet,arm+str(i),199)
            result.pop('counts')
            cases.append(dict(result,edits=changes))
        report[arm]=cases
        report[arm+'_hits']=sum(c['hit'] for c in cases)
        print(arm,report[arm+'_hits'],flush=True)
    report['control_seconds']=time.monotonic()-start
    if report['neg_hits']<=2 and report['pos_hits']>=18:
        report['eye']=trial(eye,'eye',999)
        print(report['eye'])
    report['seconds']=time.monotonic()-start
    (OUT/'screen.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['seconds'])
