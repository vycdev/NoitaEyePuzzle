"""CSV replay, matched controls and all-cut ranks. See WORK_W609 for build."""
from collections import Counter
import csv
import hashlib
import itertools
import json
import re
import subprocess
import time
from pathlib import Path
import screen as sc

def read():
    raw = {}
    for r in csv.DictReader(open('data/derived/trigrams.csv')):
        y = raw.setdefault(r['message'],[])
        assert len(y)==int(r['index'])
        a,b,c = map(int,r['digits_base5'])
        y.append(25*a+5*b+c)
    return [raw[s+str(j)] for j in range(1,6) for s in ('east','west') if j<5 or s=='east']


def destination(n,k,r):
    # Count emitted cells in all pieces preceding each original piece.
    lengths = [v-u for u,v in zip((-1,)+k,k)]
    d = []
    for base in range(0,n,26):
        count = min(n-base,26)
        seq = []
        avail = [max(0,min(count,end+1)-(end+1-w)) for end,w in zip(k,lengths)]
        for j,m in enumerate(avail):
            t = sum(v for h,v in enumerate(avail) if
                    (h>j if r=='R' else (lengths[h],h)<(lengths[j],j)))
            seq.extend(range(base+t+m-1,base+t-1,-1))
        d.extend(seq)
    assert sorted(d)==list(range(n))
    return d


def audit(packet,k,physical=None):
    rows = []
    for route in 'RS':
        ds = [destination(len(y),k,route) for y in packet]
        for before in (True,False):
            for sign in (1,-1):
                runs = [0,0]
                text = []
                for i,(y,ds_i) in enumerate(zip(packet,ds)):
                    row = ''
                    check = [None]*len(y)
                    cur = [0,0]
                    for s,t in enumerate(ds_i):
                        off = k[(s if before else t)%6]*sign
                        x = (y[t]-off)%83
                        ch = sc.A[x]
                        row += ch
                        check[t]=(sc.A.index(ch)+off)%83
                        for z,ok in enumerate((ch.isupper() or ch==' ',ch.isalpha() or ch==' ')):
                            cur[z] = cur[z]+1 if ok else 0
                            runs[z] = max(cur[z],runs[z])
                    assert check==y
                    if physical:
                        assert [physical[i][0],66]+check==physical[i]
                    text.append(row)
                rows.append(runs+[text])
    return rows


def metrics(v):
    r,s = max(v[:4]),max(v[4:])
    return max(r,s),r,s,s-r


def summary(data,target):
    return [dict(at_least=sum(u>=v for u in col),equal=col.count(v),size=len(col),
                 histogram=sorted(Counter(col).items())) for col,v in zip(zip(*data),target)]


def replay(p,raw,r):
    assert audit(p,sc.CUT,raw)==r['actual']
    for k in [sc.CUT]+list(sc.cuts()):
        for route in 'RS':
            for n in range(52,78):
                d = destination(n,k,route)
                assert [d[i] for i in sc.coords(n,k,route)]==list(range(n))
    out = {}
    for arm,seq in [('N',((sc.CUT,sc.shuffle(p,i)) for i in range(1,100))),
                    ('cuts',((k,p) for k in sc.cuts())),
                    ('prefix',((sc.CUT,sc.shuffle(p,i,23,'prefix')) for i in range(1,1000)))]:
        data = []
        best = [[-1],[-1]]
        for i,(k,q) in enumerate(seq,1):
            for old,new in zip(p,q):
                assert sorted(old)==sorted(new) and all(a!=b for a,b in zip([66]+new,new))
                if arm=='prefix':
                    assert old[:23]==new[:23]
            rows = audit(q,k)
            if arm!='prefix':
                assert [list(k),[v[:2] for v in rows]]==r[arm]['scores'][i-1]
            data.append(metrics([v[0] for v in rows]))
            for j,row in enumerate(rows):
                for h in range(2):
                    if row[h]>best[h][0]:
                        best[h]=[row[h],i,j,row[-1]]
        if arm!='prefix':
            assert best==r[arm]['best']
        else:
            out['prefixBest']=best[0]
        out[arm] = summary(data,metrics([v[0] for v in r['actual']]))
    return out


# Independent exhaustive implementation. Concatenate with stop byte 255.
# Instead of decoding text, compute the positive and negative masks at once.
PAT = [re.compile(b'[\x01\x03]+'),re.compile(b'[\x02\x03]+')]
TABLE = [bytes(int((y-o)%83<30)+2*int((y+o)%83<30) for y in range(83)) for o in range(26)]

def lengths(k):
    return sorted(b-a for a,b in zip((-1,)+k,k))


def index(p,k,route):
    u,v = [],[]
    a = 0
    for y in p:
        for i in range(0,len(y),26):
            size = min(26,len(y)-i)
            segments = []
            j = 0
            for b in k:
                if j<size:
                    segments.append((b+1-j,list(range(a+j,a+min(b+1,size)))))
                j=b+1
            if route=='R':
                segments.reverse()
            else:
                segments.sort(key=lambda z:z[0])
            dest = {}
            for t,s in enumerate(itertools.chain.from_iterable(xs[::-1] for _,xs in segments)):
                dest[s] = a+t
            for s in range(a,a+size):
                u.append(dest[s])
                v.append(i+dest[s]-a)
            a+=size
        u.append(a)
        v.append(0)
        a+=1
    return u,v


def maxima(src,ind,k):
    tabs = [TABLE[x]+bytes(173) for x in k]
    w = bytes(tab[y] for tab,y in zip((tabs[h%6] for h in ind),src))
    return [max(map(len,pat.findall(w)),default=0) for pat in PAT]


def exact(p,r):
    wire = b''.join(bytes(row)+b'\xff' for row in p)
    ticks = [i for row in p for i in list(range(len(row)))+[0]]
    def routeinfo(k,route):
        u,v=index(p,k,route)
        return bytes(wire[i] for i in u),v
    def tests(info,k):
        src,ind=info
        return maxima(src,ticks,k)+maxima(src,ind,k)
    rev,st = (routeinfo(sc.CUT,s) for s in 'RS')
    base = tests(rev,sc.CUT)
    ref = [v[0] for v in r['actual']]
    assert base+tests(st,sc.CUT)==ref
    inp = ''.join(' '.join(map(str,[len(row)]+row))+'\n' for row in p)
    start=time.perf_counter()
    blob = subprocess.check_output(['generated/work_W609/exact'],input=inp.encode())
    print('native',time.perf_counter()-start,flush=True)
    records = blob.splitlines()
    assert len(records)==53130
    samples = {tuple(k):[v[0] for v in vs] for k,vs in r['cuts']['scores']}
    samples[sc.CUT] = ref
    stats = {s:[] for s in ['joint','boundaries','offsets','shape']}
    for short,line in zip(itertools.combinations(range(25),5),records):
        k=short+(25,)
        a=tests(rev,k)
        b=routeinfo(k,'S')
        triple = [a+tests(b,k),base+tests(b,sc.CUT),a+tests(st,k)]
        assert list(map(int,line.split()))==sum(triple,[]), k
        if k in samples:
            assert triple[0]==samples.pop(k)
        for label,v in zip(stats,triple):
            stats[label].append(metrics(v))
        if lengths(k)==lengths(sc.CUT):
            stats['shape'].append(metrics(triple[0]))
    assert not samples
    print('including Python replay',time.perf_counter()-start,flush=True)
    return {s:summary(data,metrics(ref)) for s,data in stats.items()}


if __name__=='__main__':
    start=time.perf_counter()
    raw=read()
    packet=[v[2:] for v in raw]
    result=json.loads((sc.OUT/'screen.json').read_text())
    out=exact(packet,result)
    t=time.perf_counter()
    out.update(replay(packet,raw,result))
    print('control audit',time.perf_counter()-t,'total',time.perf_counter()-start)
    for k,v in out.items():
        if k!='prefixBest':
            print(k,v[0]['size'],[(h['at_least'],h['equal']) for h in v])
    print(*out['prefixBest'][-1],sep='\n')
    (sc.OUT/'audit.json').write_text(json.dumps(out,ensure_ascii=False)+'\n')
