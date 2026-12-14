"""Variable variants per letter. Unweave by reading the two subsequences."""
import json
import subprocess
from collections import Counter
from itertools import combinations
from time import monotonic
from weave import OUT, TEXT, ARMS, windows, panels, route, rng, separate
from routes import bitpath


def grade(tag,tracks,w,path):
    cells=separate(w,path)
    assert tuple(map(len,cells))==tuple(map(len,tracks))
    symbols=[((l if tag else None,x),r) for l,row in enumerate(cells)
             for x,r in zip(tracks[l],row)]
    if len(set(symbols))!=len(set(w)):
        return None
    cap=max(Counter(x for x,r in set(symbols)).values())
    ties=sum(r in cells[0] for r in cells[1])
    return (cap,ties) if cap<=2 or (not tag and ties>=4) else None


def batch(jobs):
    cmd=''.join(' '.join(map(str,(m,*tracks,*w)))+'\n' for m,tracks,w in jobs)
    lines=subprocess.check_output(['generated/work_W664/variants'],input=cmd,text=True).splitlines()
    assert len(lines)==len(jobs)
    for (mode,tracks,w),line in zip(jobs,lines):
        fields=list(map(int,line.split()))
        assert len(fields)%4==0
        out={}
        for i in range(0,len(fields),4):
            cap,ties,count,p=fields[i:i+4]
            path=bitpath(p,len(w))
            assert grade(mode,tracks,w,path)==(cap,ties)
            out[cap,ties]=(count,''.join(map(str,path)))
        yield out


def controls():
    small=[]
    refs=[]
    for i in range(120):
        r=rng('binary',i)
        tracks=tuple(''.join(r.choices('ABC',k=r.randrange(3,7))) for _ in range(2))
        n=sum(map(len,tracks))
        m=i%2
        w=tuple(r.randrange(6) for _ in range(n))
        paths=[tuple(int(j not in idx) for j in range(n)) for idx in combinations(range(n),len(tracks[0]))]
        if i%3==0:
            it=list(map(iter,tracks))
            w=tuple(6*m*l+2*(ord(next(it[l]))-65)+r.randrange(2) for l in r.choice(paths))
        small.append((m,tracks,w))
        h=Counter(grade(m,tracks,w,path) for path in paths)
        h.pop(None,None)
        refs.append(h)
    for d,h in zip(batch(small),refs):
        assert {k:v[0] for k,v in d.items()}==h
    cases=[]
    required=[]
    for i in range(24):
        r=rng('dual',i)
        m=i%2
        path=list(route(*ARMS[i%8][:2]))
        if i>=8:
            r.shuffle(path)
        streams=list(map(iter,TEXT))
        names={}
        w=[]
        for l in path:
            c=next(streams[l])
            key=(m*l,c,0 if i==0 else r.randrange(2))
            w.append(names.setdefault(key,len(names)))
        cases.append((m,TEXT,w))
        ans=grade(m,TEXT,w,path)
        assert ans and (i or ans==(1,10))
        required.append(ans)
    for d,ans in zip(batch(cases),required):
        assert ans in d
    return len(small),len(cases)


def main():
    start=monotonic()
    out=dict(controls=controls(),fixed=[],routes=[])
    rows=list(windows(panels()))
    for kind,lead,tag in ARMS:
        path=route(kind,lead)
        hits=[]
        for n,s,w in rows:
            x=grade(tag,TEXT,w,path)
            if x:
                hits.append([n,s,*x])
        out['fixed'].append([kind,lead,tag,hits])
    print('fixed',list(map(lambda x:len(x[-1]),out['fixed'])),flush=True)
    for m in (0,1):
        dist=Counter()
        groups=[]
        for (n,s,w),d in zip(rows,batch([(m,TEXT,w) for n,s,w in rows])):
            for (cap,ties),(count,path) in d.items():
                dist[cap,ties]+=count
                groups.append([n,s,cap,ties,count,path])
        print(m,dist,len(groups),monotonic()-start,flush=True)
        out['routes'].append(dict(histogram=[[a,b,v] for (a,b),v in sorted(dist.items())],groups=groups))
    out['seconds']=monotonic()-start
    (OUT/'variants.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
