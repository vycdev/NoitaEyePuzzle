from arcs import *

def tag_id(mode,p):
    if mode=='common':return 83
    if mode=='independent':return 83+p
    return mode[p]

def tagged(p,x,mode):
    # Convert occurrences to tagged pop/push events for the constraint graph.
    opens={}
    seq=[]
    for i,v in enumerate(x):
        if v in opens:seq.append(opens.pop(v))
        if v in x[i+1:]:
            tag=v if i or mode=='ordinary' else tag_id(mode,p)
            if not seq or seq[-1]!=tag:seq.append(tag)
            opens[v]=tag
    assert not opens
    return (p,0,seq)

def graph_tags(runs,mode):
    # Each tagged arc has separate pop and push events. Recover its endpoints
    # directly too because two consecutive arcs can have different tags.
    tags=[tagged(p,x,mode) for p,a,x in runs]
    h=sweep(tags)[0]
    g=[dict.fromkeys(h[0],0) for _ in range(2)]
    for p,a,x in runs:
        arcs=links(x)
        for (i,j),(k,l) in itertools.combinations(arcs,2):
            if k>=j:continue
            u=x[i] if i or mode=='ordinary' else tag_id(mode,p)
            v=x[k]
            t=int(j>l)
            g[t][u]|=1<<v
            g[t][v]|=1<<u
    assert h==g
    return g,h,tags

def evaluate(mask,mode='ordinary',audit=False):
    runs=[(p,0,x[0 if mask>>p&1 else 1:]) for p,_,x in data]
    if mode=='ordinary':
        g,b,n=conflicts(runs)
        h=sweep(runs)[0]
        assert h==g
        test=runs
    else:
        assert mask==511
        g,h,test=graph_tags(runs,mode)
        n=sum(len(x)-len(set(x)) for p,a,x in runs)
    z=(second if audit else first)(h if audit else g,8,8)
    check(z,test,8,8,n)
    assert z['status']!='UNKNOWN'
    if z['status']=='SAT' and mode!='ordinary':
        for p,a,x in runs:
            lane=[[] for _ in range(16)]
            route=z['route']
            open_at={}
            for i,v in enumerate(x):
                if v in open_at:
                    d=open_at.pop(v)
                    assert lane[d].pop(-1 if d<8 else 0)==v
                if v in x[i+1:]:
                    d=route[v] if i else route[tag_id(mode,p)]
                    open_at[v]=d
                    lane[d].append(v)
            assert not any(lane)
    return z

def subsets():
    # Resolve first by endpoint bounds. Each answer classifies a downset or upset.
    todo=set(range(512))
    memo={}
    while todo:
        mask=max(todo,key=lambda x:(min(sum((x&y)==x for y in todo),sum((x&y)==y for y in todo)),-x))
        r=memo[mask]=evaluate(mask)
        if r['status']=='SAT':todo={y for y in todo if y&mask!=y}
        else:todo={y for y in todo if y&mask!=mask}
        print(mask,r['status'],len(todo),flush=True)
    lo=[m for m,r in memo.items() if r['status']=='UNSAT']
    hi=set(memo)-set(lo)
    fails=sorted(m for m in lo if not any(t!=m and t&m==t for t in lo))
    works=sorted(m for m in hi if not any(t!=m and t&m==m for t in hi))
    cases=Counter()
    for m in range(512):
        ok=any(t&m==m for t in works)
        assert ok!=any(t&m==t for t in fails)
        if ok:cases[size(m)]+=1
    print(fails,works,cases,flush=True)
    for m in fails:
        z=evaluate(m,audit=True)
        assert z['status']=='UNSAT'
        memo[m]['audit']=z
    return dict(minimal=fails,maximal=works,feasible=cases,tests=memo)

if __name__=='__main__':
    data=frames()['body']
    first=Native('typed')
    second=Native('partition')
    start=time.perf_counter()
    d=dict(closes=[x.index(66,1) for p,a,x in data])
    for mode in ('common','independent'):
        r=d[mode]=evaluate(511,mode)
        print(mode,r['status'],flush=True)
        if r['status']=='SAT':break
        z=r['audit']=evaluate(511,mode,True)
        assert z['status']=='UNSAT'
    d.update(subsets())
    d['wall']=time.perf_counter()-start
    (out/'heads.json').write_text(json.dumps(d,separators=(',',':'))+'\n')
    first.close()
    second.close()
