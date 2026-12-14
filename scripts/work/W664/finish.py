"""Verify every selected path. Keep a shortest example per flag vector."""
import json
from collections import Counter
from subprocess import check_output
from time import monotonic
from lattice import TMP, flags
from weave import OUT, TEXT, ARMS, panels, rng, route, edges, separate, pattern, check_hit, WORDS
from routes import bitpath, encode


def evaluate(v,jobs):
    cmd=' '.join(map(str,(*TEXT,len(v)-1,len(jobs),*v[1:])))+'\n'
    cmd+=''.join(' '.join(map(str,(flag,*fixed)))+'\n' for flag,fixed in jobs)
    lines=check_output([str(TMP/'finish')],input=cmd,text=True).splitlines()
    ref=check_output([str(TMP/'interval')],input=cmd,text=True).splitlines()
    assert len(lines)==len(ref)==len(jobs)
    for (f,fixed),line,answer in zip(jobs,lines,ref):
        raw=iter(map(int,line.split()))
        starts=list(map(int,answer.split()))
        row=[]
        for mode,expected in enumerate(starts):
            left=next(raw)
            assert left==expected
            if left:
                path=bitpath(next(raw),31)
                positions=[next(raw) for j in range(31)]
                assert positions==sorted(set(positions)) and left==positions[0]
                assert positions[-1]==max(fixed)
                assert path.count(0)==13 and flags(TEXT,path)==f
                t=encode(TEXT,path,0)
                y=[v[j] for j in positions]
                z=separate(y,path)
                u=separate(t,path)
                assert tuple(''.join(x[0] for x in part) for part in u)==TEXT
                assert edges(u[0]+u[1])<=edges(z[0]+z[1])
                projected=tuple(x for g in separate(positions,path) for x in g)
                assert all(not a or a==b for a,b in zip(fixed,projected))
                if mode:
                    assert pattern(t)==pattern(y)
                    check_hit(y,[(None,c,b) for c,l,b in t],path,WORDS)
                row.append([positions[-1]-left+1,''.join(map(str,path)),positions])
            else:
                row.append(None)
        assert not list(raw)
        yield row


def controls():
    for i in range(24):
        r=rng('complete10',i)
        path=list(route(*ARMS[i%8][:2]))
        if i>=4:
            r.shuffle(path)
        v=[66]+list(range(32,78))
        pos=sorted(r.sample(range(1,len(v)),31)) if i>=8 else list(range(5,36))
        t=encode(TEXT,path,0)
        for j,c in zip(pos,pattern(t)):
            v[j]=c
        anchor=tuple(s if t.count(x)>1 else 0 for s,x in zip(pos,t))
        fixed=tuple(s for k in (0,1) for s,l in zip(anchor,path) if l==k)
        f=flags(TEXT,path)
        weak,strong=next(evaluate(v,[(f,fixed)]))
        assert weak[0]<=strong[0]<=pos[-1]-pos[0]+1
        a,b=sorted(set(v[j] for j in fixed if j))[:2]
        bad=[a if x==b else x for x in v]
        weak,strong=next(evaluate(bad,[(f,fixed)]))
        assert weak and not strong
    return 24


def main():
    start=monotonic()
    out=dict(controls=controls(),panels={})
    print('plants',out['controls'],flush=True)
    for n,v in panels().items():
        rows=json.loads((TMP/(n+'.json')).read_text())
        if not rows:
            continue
        best={}
        counts=[Counter(),Counter()]
        for f,group in rows:
            best[f]=[None,None]
            for sol in evaluate(v,[(f,tuple(g)) for g in group]):
                for k,hit in enumerate(sol):
                    if hit:
                        counts[k][hit[0]]+=1
                        if not best[f][k] or best[f][k][0]>hit[0]:
                            best[f][k]=hit
        out['panels'][n]=dict(projection_lengths=counts,best=best)
        for k in (0,1):
            hits=[(pair[k][0],f,pair[k]) for f,pair in best.items() if pair[k]]
            print(n,k,sum(counts[k].values()),len(hits),min(hits,default=None),monotonic()-start,flush=True)
    out['seconds']=monotonic()-start
    (OUT/'finish.json').write_text(json.dumps(out,separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
