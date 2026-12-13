"""Measure the evidence at the joins that actually change in the two routes."""
import bisect
import itertools
import json
import math
import time
from audit609 import destination
import screen as sc

LENS=[n-1 for n in sc.LENGTHS]


def weights(training):
    counts=[[1]*30 for _ in range(30)]
    for v in training:
        x=list(map(sc.A.index,v))
        for a,b in zip(x,x[1:]):
            counts[a][b]+=1
    left=list(map(sum,counts))
    right=list(map(sum,zip(*counts)))
    total=sum(left)
    return [[math.log(total*counts[i][j]/left[i]/right[j]) if i<30 and j<30 else 0
             for j in range(83)] for i in range(83)]


def differences(n):
    edges=[]
    for route in 'RS':
        d=destination(n,sc.CUT,route)
        edges.append(set(zip(d,d[1:])))
    a,b=edges
    assert len(a)==len(b)==n-1
    return sorted(a-b),sorted(b-a)


DIFF=[differences(n) for n in LENS]


def compare(packet,sign,w,stored=None):
    raw=[]
    for route in 'RS':
        rows=[sc.decode(y,sc.CUT,(route,'after',sign)) for y in packet]
        if stored:
            assert [''.join(sc.A[v] for v in row) for row in rows]==stored[route]
        raw.append(math.fsum(w[a][b] for row in rows for a,b in zip(row,row[1:])))
    scores=[0.,0.]
    ordinary=[0,0]
    for y,changes in zip(packet,DIFF):
        z=[(v+83-sign*sc.CUT[i%6])%83 for i,v in enumerate(y)]
        for j,edges in enumerate(changes):
            for a,b in edges:
                scores[j]+=w[z[a]][z[b]]
                ordinary[j]+=int(max(z[a],z[b])<30)
    delta=scores[1]-scores[0]
    assert abs(delta-(raw[1]-raw[0]))<1e-8
    return delta,ordinary


def calibration(books,lang,w):
    out=[]
    for j in (2,3,6,7):
        m=sc.MENU[j]
        direction=1 if m[0]=='S' else -1
        for case in range(1,33):
            r=sc.rng(f'joins-{lang}-{j}',case)
            g=sc.rng(f'degrade-{lang}-{j}',case)
            clean=[]
            mixed=[]
            attempts=[]
            for n in LENS:
                ends=list(itertools.accumulate(len(v)-n+1 for v in books))
                for k in range(1,50001):
                    u=r.randrange(ends[-1])
                    i=bisect.bisect_right(ends,u)
                    a=u-(ends[i-1] if i else 0)
                    x=list(map(sc.A.index,books[i][a:a+n]))
                    y=sc.forward(x,sc.CUT,m)
                    if all(v!=z for v,z in zip([66]+y,y)):
                        assert sc.decode(y,sc.CUT,m)==x
                        attempts.append(k)
                        clean.append(y)
                        pos=g.randrange(n-25)
                        xx=[v if pos<=t<pos+26 else g.randrange(83) for t,v in enumerate(x)]
                        yy=sc.forward(xx,sc.CUT,m)
                        assert sc.decode(yy,sc.CUT,m)==xx
                        mixed.append(yy)
                        break
                else:
                    raise RuntimeError('cap')
            out.append([lang,j,case,sum(attempts),direction*compare(clean,m[2],w)[0],
                        direction*compare(mixed,m[2],w)[0]])
    return out


if __name__=='__main__':
    start=time.perf_counter()
    tables={}
    stats=[]
    for lang,verses in sc.books():
        tables[lang]=weights(verses[:25])
        sample=calibration(verses[25:],lang,tables[lang])
        stats.extend(sample)
        for j in (2,3,6,7):
            print(lang,j,[sum(v[h]>1e-8 for v in sample if v[1]==j) for h in (4,5)])
    print('changed edges',list(map(lambda e:len(e[0]),DIFF)),flush=True)
    literal=json.loads((sc.OUT/'screen.json').read_text())['actual']
    p=sc.eyes()[2]
    selected=[]
    details=[]
    for i in range(1000):
        q=p if not i else sc.shuffle(p,i,23,'prefix')
        scores=[]
        for j,sign in enumerate((1,-1)):
            for lang,w in tables.items():
                ref=None if i else dict(R=literal[2+j][-1],S=literal[6+j][-1])
                delta,used=compare(q,sign,w,ref)
                if i==0:
                    details.append([sign,lang,delta,used])
                scores.append(abs(delta))
        selected.append(max(scores))
    print(details,sum(v>=selected[0]-1e-8 for v in selected[1:]))
    (sc.OUT/'joins.json').write_text(json.dumps(dict(calibration=stats,observed=details,
                 maxima=selected),separators=(',',':'))+'\n')
    print('seconds',time.perf_counter()-start)
