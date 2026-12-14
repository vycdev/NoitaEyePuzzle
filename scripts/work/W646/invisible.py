from draws import *
import subprocess,time,itertools
from collections import Counter

def analyze(c,pair,it):
    key=(*pair,c['key'][2])
    w=emit(c['plain'],key)
    counts=Counter(sum(w,[]))
    opts=[]
    best=(-1,[])
    for j in range(9):
        line=list(map(int,next(it).split()))
        top,i,u,k,v=line[:5]
        if top>0:best=max(best,(top,[(j,i,u),(j,k,v)]))
        for t in range(5,len(line),5):
            s,i,u,_,_=line[t:t+5]
            opts.append((s,j,i,u))
    one=max(opts)
    best=max(best,(one[0],[one[1:]]),key=lambda p:p[0])
    # At most one other old label is forbidden by support. The
    # per-label panel maxima therefore suffice for cross-panel combinations.
    for left,right in itertools.combinations(opts,2):
        s,j,i,u=left
        r,l,k,v=right
        if j==l or s+r<=best[0]:continue
        if counts[w[j][i]]==2 and w[j][i]==w[l][k]:continue
        best=(s+r,[(j,i,u),(l,k,v)])
    for d,mods in [(one[0],[one[1:]]),best]:
        alt=[row[:] for row in w]
        for j,i,u in mods:alt[j][i]=u
        packet_shape(alt)
        assert hamming(alt,w)==len(mods)
        other=audit.invert(alt,key)
        assert emit(other,key)==alt and audit.forward(other,key)==alt
        assert hamming(c['plain'],other)==d and max(map(max,other))<29
        assert all((x-y)%13==0 for p,q in zip(c['plain'],other) for x,y in zip(p,q))
        good=False
        for j,i,u in mods:
            mid=[row[:] for row in w]
            if len(mods)==1:u=next(v for v in range(83) if v!=u and v not in w[j][i-1:i+2])
            mid[j][i]=u
            try:packet_shape(mid)
            except ValueError:continue
            assert hamming(mid,alt)==hamming(mid,w)==1
            good=True
        assert good
        assert pair[1]==1 or d<=(14 if pair[1]==2 else 1)*len(mods)
        for panel,row in enumerate(c['plain']):
            targets={i for j,i,v in mods if j==panel}
            x=[0]+row[1:]
            q=[0]+other[panel][1:]
            # Walk ancestry to nearest edit, including nested edits.
            for t in range(1,len(x)):
                h=t;depth=0
                while h>0 and h not in targets:
                    h=h-1-(x[h-1]+pair[0])%13
                    depth+=1
                expected=(q[h]-x[h])*(-pair[1])**depth if h>0 else 0
                assert q[t]-x[t]==expected
    return dict(pair=pair,one=one,best=best)

if __name__=='__main__':
    start=time.monotonic()
    cases=generate(sources()[0],'development',False)
    lines=[]
    for c in cases:
        for p in running.PAIRS:
            w=emit(c['plain'],(*p,c['key'][2]))
            d=Counter(sum(w,[]))
            for r,x in zip(w,c['plain']):
                lines.append(' '.join(map(str,[*p,len(r),*[d[i] for i in range(83)],*r,*x[1:]])))
    raw=subprocess.check_output([BULK/'invisible'],text=True,input='\n'.join(lines)+'\n').splitlines()
    visits,cpu=raw.pop().split()
    it=iter(raw)
    rows=[dict(case=i,**analyze(c,p,it)) for i,c in enumerate(cases) for p in running.PAIRS]
    assert next(it,None) is None
    for b in range(1,9):
        group=[q for q in rows if q['pair'][1]==b]
        print(b,max(q['one'][0] for q in group),max(q['best'][0] for q in group))
    write(OUT/'invisible.json',dict(visits=int(visits),cpu=float(cpu),wall=time.monotonic()-start,rows=rows))
