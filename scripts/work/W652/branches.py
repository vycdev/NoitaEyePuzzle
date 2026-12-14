from prefix import *
from collections import defaultdict

def run(lang,t,ids,xs,opts):
    x=[xs[i] for i in ids]
    menus=[opts[i] for i in ids]
    length=next(j for j in range(1,100) if len({w[j] for w in x})>1)-1
    assert len({w[length+1] for w in x})==len(ids)
    groups=[]
    for row in menus:
        by=defaultdict(dict)
        for loc,s,h in row:
            if h>=t:by[s[:min(length,t)]].setdefault(s[:t],loc)
        groups.append(by)
    common=sorted(set.intersection(*(set(g) for g in groups)))
    histogram=Counter()
    tests=0;legal=0;witness=None
    for k in common:
        choices=[g[k] for g in groups]
        if length<t:
            branches=set(s[length] for q in choices for s in q)
            histogram[len(branches)]+=1
            if len(branches)<len(ids):continue
        for z in it.product(*choices):
            tests+=1
            if tests>2000000:raise TimeoutError
            if length<t and len(set(s[length] for s in z))<len(ids):continue
            u=sum((triples(y[:t+1],s) for y,s in zip(x,z)),[])
            if sorted_check(u)[1][0]==len(u):
                legal+=1
                if witness is None:
                    witness=[q[s] for q,s in zip(choices,z)]
                    complete(u,1)
    replay=decision(x,menus,1,t)
    assert replay['answer']!='cap' and bool(replay['answer'])==bool(legal)
    return dict(panels=ids,common=length,shared=len(common),branch_count=histogram,
                tested=tests,unique=legal,example=witness,replay=replay)
start=time.monotonic()
report={}
xs=paths()
for l,t in [('EN',25),('FI',20)]:
    opts=source(l,1)
    report[l]=[run(l,t,ids,xs,opts) for p in [(0,1,2),(6,7,8)] for k in [2,3] for ids in it.combinations(p,k)]
    print(l,[(r['panels'],r['branch_count'],r['unique']) for r in report[l]],flush=True)
report['seconds']=time.monotonic()-start
(O/'branches.json').write_text(json.dumps(report)+'\n')
