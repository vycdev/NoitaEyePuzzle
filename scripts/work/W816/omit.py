"""Whole-panel deletion bounds. Unchecked cases never supply exclusions."""
from itertools import combinations
from scan import *
from test import plant as verse

def check(proc,cat):
    cases=[]
    for cid,e in product(IDS,(1,-1)):
        c,wires,js,word,first,d,U,V=verse(cid,e,'independent','omit')
        ys,_=I.traces(c,wires)
        replay(c,wires,ys,first,U,V,js)
        R,edges,rev,ev=groups(c,wires,ys)
        assert first in R and all((U[g]-V[h])%30 in S for (g,h),S in rev.items())
        w=rng('subset',cid,e).sample(wires,7)
        z=submit(proc,c,w,4,cat[30].index(c.C),1,0.5)
        assert z['yes'] or z['unknown']
        cases.append([cid,e,z['yes'],z['nodes']])
    return cases

def batch(proc,fast,cat,samples,omit,budget,first,previous=None):
    start=process_time()
    task=[]
    for name,wires,decks in samples:
        for cid in IDS:
            c=I.cell(cid,decks)
            for removed in combinations(range(9),omit):
                if previous is not None and not all((name,cid,q) in previous for q in combinations(removed,omit-1)):
                    continue
                task.append(((name,cid,removed),c,[w for j,w in enumerate(wires) if j not in removed]))
    out={}
    a=b=0.
    for turn,p in enumerate((proc,fast)):
        retry=[]
        for i,(ident,c,w) in enumerate(task):
            cap=(budget-5-(process_time()-start)-max(a,b))/(len(task)-i)
            if turn==0:cap=min(cap,first)
            out.setdefault(ident,[])
            if cap<0.0005:continue
            z=submit(p,c,w,4,cat[30].index(c.C),cap,cap)
            a+=z['cpu']-z['b'];b+=z['cpu']-z['a']
            status=next((k for k in ('barred','reset','local','proof','yes','unknown') if z[k]),'unknown')
            out[ident].append([status,z['nodes'],z['checked'],z.get('fail')])
            if status=='unknown':retry.append((ident,c,w))
        print(len(samples),omit,turn,len(task),len(retry),process_time()-start,a,b,flush=True)
        task=retry
        if not task:break
    return dict(cpu=[process_time()-start,a,b],cases=[[*ident,history] for ident,history in out.items()])

if __name__=='__main__':
    I.prepare()
    with process('scan') as proc,process('weighted') as fast:
        cat,_=catalogue(proc)
        catalogue(fast)
        report=dict(practice=[check(p,cat) for p in (proc,fast)])
        w,_=public()
        samples=list(packets(w))
        for name,group,budget,cap in (('null',samples[:-1],110,.01),('eyes',samples[-1:],250,.2)):
            report[name]=batch(proc,fast,cat,group,2,budget,cap)
            print(name,Counter(hist[-1][0] if hist else 'UNKNOWN' for *_,hist in report[name]['cases']),flush=True)
            save('omissions',report)
