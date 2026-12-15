"""One exact decision per union of unfinished synthetic terminal questions."""
import json
from itertools import product
from time import process_time,monotonic
from collections import defaultdict,Counter
import model as M
import practice,terminal,depth
from model import D,rng
from decision import decide,process


def union(proc,m,ng,normal,options,limits):
    graph=normal.copy()
    extra=[f'{ng} {len(options)}']
    for e,alts in options.items():
        graph[e]=alts|normal[e] if len(options)>1 else alts
        extra.append('%d %d %d %d'%(*e,D.bits(normal[e]),D.bits(alts)))
    info,sol=decide(proc,m,{k:D.bits(x) for k,x in graph.items()},graph,limits,extra)
    if sol is not None:
        bad={e for e,s in normal.items() if (sol[e[0]]-sol[e[1]])%m not in s}
        good=[e for e,s in options.items() if (sol[e[0]]-sol[e[1]])%m in s and bad<={e}]
        assert good
        return info,sol,good
    return info,None,[]


def tiny(proc):
    r=rng('bundle')
    counts=Counter()
    for test in range(600):
        m=2+test%3
        normal={(g,t):set(D.members(r.randrange(1,1<<m))) for g in range(3) for t in range(3,6)}
        options={(r.randrange(3),t):set(D.members(r.randrange(1<<m))) for t in range(3,4+test%3)}
        expected=False
        for e,vals in options.items():
            rules=normal|{e:vals}
            if any(all((v[a]-v[b])%m in d for (a,b),d in rules.items()) for v in product(range(m),repeat=6)):
                expected=True
                break
        status,sol,good=union(proc,m,3,normal,options,(1,1))
        assert status['F']!='UNKNOWN' and (sol is not None)==expected
        counts[status['F']]+=1
    return counts


def extra_packet(proc,cid,mode,unfinished,end):
    c,w,js,r,H,k=practice.plant(cid,mode,'anchor')
    R,normal=M.forward(c,w)
    assert r in R and all(normal.values())
    unknown={}
    def setup(e,base,rev,choices,rows,truth,verify):
        observed=set()
        for h,q in sorted(depth.incident(30,e,rev,truth)):
            j=(h-q)%30
            if rows[j]-observed:
                verify(j,truth|{e[0]:h,e[1]:q})
                observed.update(rows[j])
        assert all(rev.get(key)==s for key,s in normal.items() if key!=e)
        return e,observed,choices,rows,verify
    for earlier in unfinished:
        p=earlier['panel']
        e,s,allowed,rows,verify=terminal.holdout(proc,c,w,r,H,k,p,end,project=setup)
        assert len(s)==earlier['fixed']
        unknown[e]=(s,allowed,rows,verify,earlier)
    assert len(unknown)==len({t for g,t in unknown})==len(unfinished)
    a=b=0
    calls=[]
    exact=False
    while True:
        options={e:{j for j in allowed if rows[j]-s} for e,(s,allowed,rows,verify,_) in unknown.items()}
        options={e:vals for e,vals in options.items() if vals}
        if not options:
            exact=True
            break
        limits=tuple(min(90-u,(end-monotonic())/2) for u in (a,b))
        if min(limits)<=0:
            break
        info,sol,good=union(proc,30,83,normal,options,limits)
        calls.append(info)
        a+=info['a']
        b+=info['b']
        if not sol:
            exact=info['F']!='UNKNOWN'
            break
        for e in good:
            s,allowed,rows,verify,_=unknown[e]
            j=(sol[e[0]]-sol[e[1]])%30
            verify(j,sol)
            s.update(rows[j])
    result=[]
    for e,(s,allowed,rows,verify,old) in unknown.items():
        ok=exact or all(rows[j]<=s for j in allowed)
        assert not ok or len(s)>=old['size']
        result.append(dict(panel=old['panel'],complete=ok,size=max(len(s),old['size']),previous=old['size']))
    return dict(cid=cid,mode=mode,cases=result,calls=calls,search=a,replay=b)


if __name__=='__main__':
    M.prepare()
    t,w=process_time(),monotonic()
    path=M.OUT/'bundle.json'
    result=json.loads(path.read_text()) if path.exists() else dict(wall=0,python=0,packets=[])
    seconds,cpu=result['wall'],result['python']
    end=w+899-seconds
    done={(p['cid'],p['mode']) for p in result['packets']}
    earlier=json.loads((M.OUT/'depth.json').read_text())
    groups=defaultdict(list)
    for row in earlier['cases']:
        groups[row['cid'],row['mode']].append(row)
    with process('joint') as proc:
        if 'tiny' not in result:
            result['tiny']=tiny(proc)
            print(result['tiny'],flush=True)
        for key,rows in groups.items():
            if len(rows)<9 or key in done:
                continue
            unfinished=[x for x in rows if not x['complete']]
            if not unfinished or monotonic()>=end:
                continue
            rec=extra_packet(proc,*key,unfinished,end)
            print(key,rec,flush=True)
            result['packets'].append(rec)
            result.update(wall=seconds+monotonic()-w,python=cpu+process_time()-t)
            M.save('bundle',result)
        result.update(wall=seconds+monotonic()-w,python=cpu+process_time()-t)
        M.save('bundle',result)
