"""Enumerate attainable flag vectors, then project repeated letters."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from time import monotonic
import json
from weave import OUT, TEXT, ARMS, panels, rng, route, pattern, edges
from routes import encode

TMP=Path('generated/work_W664')


def vectors(tracks):
    states={(0,'',0,0):1}
    for j in range(sum(map(len,tracks))):
        d=Counter()
        for (i,c,b,f),num in states.items():
            for l,k in enumerate([i,j-i]):
                if k>=len(tracks[l]):
                    continue
                x=tracks[l][k]
                q=int(x==c and b==0)
                d[i+1-l,x,q,f+(q<<(len(tracks[0])*l+k))]+=num
        states=d
    total=Counter()
    for (i,c,b,f),num in states.items():
        total[f]+=num
    return total


def flags(tracks,path):
    idx=[0,len(tracks[0])]
    f=0
    for l,t in zip(path,encode(tracks,path,0)):
        f|=t[-1]<<idx[l]
        idx[l]+=1
    return f


def project(tracks,v,masks,program):
    args=(*tracks,len(v),len(masks),*v,*masks)
    data=' '.join(map(str,args))+'\n'
    result=check_output([str(TMP/program)],input=data,text=True)
    total=0
    ans=defaultdict(set)
    checked=set()
    for line in result.splitlines():
        c,f,*values=line.split()
        f=int(f)
        if c=='T':
            count,solutions=map(int,values)
            assert solutions==len(ans.get(f,())) and f not in checked
            checked.add(f)
            total+=count
        else:
            assert c=='A'
            ans[f].add(tuple(map(int,values)))
    assert checked==set(masks)
    return total,dict(ans)


def controls(program):
    for i in range(36):
        r=rng('lattice',i)
        tracks=tuple(''.join(r.choices('ABCD',k=r.randrange(2,5))) for _ in range(2))
        n=sum(map(len,tracks))
        v=r.choices(range(4),k=n+2)
        truth=defaultdict(set)
        paths=Counter()
        for idx in combinations(range(n),len(tracks[0])):
            path=tuple(int(j not in idx) for j in range(n))
            t=encode(tracks,path,0)
            f=flags(tracks,path)
            paths[f]+=1
            for sel in combinations(range(1,len(v)+1),n):
                if edges(t)<=edges([v[j-1] for j in sel]):
                    anchor=tuple(s if t.count(x)>1 else 0 for s,x in zip(sel,t))
                    truth[f].add(tuple(s for k in (0,1) for s,l in zip(anchor,path) if l==k))
        assert paths==vectors(tracks)
        assert project(tracks,v,list(paths),program)[1]==truth
    for i in range(24):
        r=rng('plant10',i)
        path=list(route(*ARMS[i%8][:2]))
        if i>=4:
            r.shuffle(path)
        f=flags(TEXT,path)
        t=encode(TEXT,path,0)
        v=list(range(32,78))
        pos=sorted(r.sample(range(1,len(v)+1),31))
        for j,c in zip(pos,pattern(t)):
            v[j-1]=c
        anchor=tuple(s if t.count(x)>1 else 0 for s,x in zip(pos,t))
        planted=tuple(s for k in (0,1) for s,l in zip(anchor,path) if l==k)
        assert planted in project(TEXT,v,[f],program)[1][f]
    return [36,24]


def main(program):
    start=monotonic()
    checks=controls(program)
    v=vectors(TEXT)
    if program=='lattice':
        stream=check_output([str(TMP/program)],input=' '.join(TEXT)+' 0 0\n',text=True)
        assert dict(tuple(map(int,x.split())) for x in stream.splitlines())==v
    out=dict(controls=checks,vectors=len(v),paths=sum(v.values()),panels={})
    print(checks,len(v),sum(v.values()),monotonic()-start,flush=True)
    for n,w in panels().items():
        tests,ans=project(TEXT,w[1:],sorted(v),program)
        rows=[[f,sorted(d)] for f,d in sorted(ans.items())]
        path=TMP/(n+'.json')
        content=json.dumps(rows,separators=(',',':'))
        if program=='lattice':
            path.write_text(content)
        else:
            (TMP/('back-'+n+'.json')).write_text(content)
        out['panels'][n]=dict(checks=tests,feasible=len(ans),placements=sum(map(len,ans.values())))
        print(n,out['panels'][n],monotonic()-start,flush=True)
    out['seconds']=monotonic()-start
    (OUT/(program+'.json')).write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    import sys
    if sys.argv[1]=='compare':
        import hashlib
        manifest={}
        for n in panels():
            b=(TMP/(n+'.json')).read_bytes()
            assert b==(TMP/('back-'+n+'.json')).read_bytes()
            manifest[n]=[len(b),hashlib.sha256(b).hexdigest()]
        (OUT/'projections.json').write_text(json.dumps(manifest,indent=2)+'\n')
        print(manifest)
    else:
        main(sys.argv[1])
