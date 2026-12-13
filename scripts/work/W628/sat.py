"""List-coloring SAT with conflict learning. Retain a RUP log, recheck with clause scans."""
from audit import *
from collections import defaultdict

def cdcl(clauses,cap=500):
    occurs=defaultdict(list)
    trail=[]
    reason={}
    level={}
    activity=Counter()
    proof=[]
    stamp=1.
    def add(c):
        for x in c: occurs[x].append(c)
    def push(x,c):
        assert abs(x) not in level
        level[abs(x)]=depth
        reason[x]=c
        trail.append(x)
    depth=0
    conflict=None
    for c in clauses:
        add(c)
        if len(c)==1 and c[0] not in reason:
            if -c[0] in reason: conflict=c
            else:push(c[0],c)
        if not c:conflict=c
    head=0
    positive=[c for c in clauses if c and c[0]>0]
    while True:
        while head<len(trail) and conflict is None:
            v=trail[head]
            head+=1
            for c in occurs[-v]:
                if any(x in reason for x in c):continue
                rem=[x for x in c if -x not in reason]
                if not rem:
                    conflict=c
                    break
                if len(rem)==1:push(rem[0],c)
        if conflict is not None:
            if not depth:return None,proof+[()]
            if len(proof)>=cap:raise TimeoutError
            # Resolve latest implication until a single literal is at current depth.
            learnt=set(conflict)
            for x in reversed(trail):
                if -x not in learnt:continue
                if sum(level[abs(y)]==depth for y in learnt)==1:break
                learnt.remove(-x)
                learnt.update(y for y in reason[x] if y!=x)
            unit,=[x for x in learnt if level[abs(x)]==depth]
            depth=max((level[abs(x)] for x in learnt if x!=unit),default=0)
            while trail and level[abs(trail[-1])]>depth:
                x=trail.pop()
                del level[abs(x)],reason[x]
            head=len(trail)
            clause=tuple(sorted(learnt))
            for x in clause: activity[abs(x)]+=stamp
            stamp*=1.025
            if stamp>1e90:
                for x in activity:activity[x]*=1e-90
                stamp*=1e-90
            proof.append(clause)
            add(clause)
            push(unit,clause)
            conflict=None
            continue
        choices=[[x for x in c if -x not in reason] for c in positive if not any(x in reason for x in c)]
        if not choices:return {x for x in reason if x>0},proof
        options=min(choices,key=lambda a:(len(a),-sum(activity[x] for x in a)))
        depth+=1
        push(max(options,key=lambda x:(activity[x],-len(occurs[-x]))),None)

def rup(clauses,proof):
    # Independent verifier. Assume negation of next lemma, force all units to conflict.
    assert not proof[-1]
    bank=list(clauses)
    for c in proof:
        false=set(c)
        while True:
            count=len(false)
            for row in bank:
                left=set(row)-false
                if not left:break
                if len(left)==1:false.add(-left.pop())
            else:
                assert len(false)>count
                continue
            break
        bank.append(c)

def exact(xs,d,m):
    g,p=events(xs)
    groups=d['groups']
    q=d['clique']
    for k in range(len(q),len(groups)):
        formula=cnf(g,q,k)
        sol,proof=cdcl(formula)
        if sol is not None:
            groups=[[v] for v in q]+[[] for _ in range(k-len(q))]
            for v in g:
                if v not in q:
                    groups[next(i for i in range(k) if 1+v*k+i in sol)].append(v)
            break
        last=proof
    verify(xs,q,groups)
    ans=dict(clique=q,groups=groups,lo=len(groups))
    if len(groups)>len(q):
        if len(last)>50:print('proof',m,len(last),flush=True)
        rup(cnf(g,q,len(groups)-1),last)
        ans['rup']=last
    return ans

if __name__=='__main__':
    from subsets import subsets
    from frontier import trade
    for frame,t in [('body',0),('payload',1)]:
        start=time.perf_counter()
        x=[s[t:] for s in inputs()]
        d={int(k):v for k,v in json.loads((TMP/(frame+'_better.json')).read_text()).items()}
        for m,xs in subsets(x):
            try:d[m]=exact(xs,d[m],m)
            except TimeoutError:print('CAP',frame,m,flush=True)
            if m%64==0:print(frame,m,time.perf_counter()-start,flush=True)
        (TMP/(frame+'_partial.json')).write_text(json.dumps(d))
        if any(len(v['groups'])>len(v['clique']) and 'rup' not in v for v in d.values()):continue
        front=trade({m:v['lo'] for m,v in d.items()})
        print(frame,front,Counter(len(v.get('rup',[])) for v in d.values()),time.perf_counter()-start,flush=True)
        (OUT/(frame+'_exact.json')).write_text(json.dumps(dict(costs=d,front=front),separators=(',',':'))+'\n')
