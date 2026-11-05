"""Independent exact-cover search for invariant triples, using Python bitsets.
Each pair class has one shared truth value. A true class requires every one of
its pairs to be covered by a selected triple. A missing pair makes its class
false, deleting all triples containing any pair in that class. All points have
exactly one selected triple. Branch exhaustively on a minimum-size constraint.
"""
from rt1065_common import *
def exact3(maps,seconds=60):
    start=time.monotonic();deadline=start+seconds;forced={v for f in maps for a,c in f.items() if a!=c for v in [a,c]}
    if len(forced)>81:return dict(status='UNSAT',reason='active size')
    results=[]
    for inactive in itertools.combinations(sorted(set(range(83))-forced),2):
        active=sorted(set(range(83))-set(inactive));pairs=list(itertools.combinations(active,2));ix={p:k for k,p in enumerate(pairs)};par=list(range(len(pairs)))
        def find(i):
            while par[i]!=i:par[i]=par[par[i]];i=par[i]
            return i
        def pair(a,c):return ix[(min(a,c),max(a,c))]
        for f in maps:
            for a,c in itertools.combinations(sorted(set(f)&set(active)),2):par[find(pair(a,c))]=find(pair(f[a],f[c]))
        classes=collections.defaultdict(list)
        for p,i in ix.items():classes[find(i)].append(p)
        ids={r:k for k,r in enumerate(classes)};eq={p:ids[find(i)] for p,i in ix.items()};edges=[classes[r] for r in classes]
        bad={r for r,es in enumerate(edges) if any(n>2 for n in collections.Counter(x for p in es for x in p).values())}
        triples=[t for t in itertools.combinations(active,3) if all(eq[p] not in bad for p in itertools.combinations(t,2))]
        vmask={a:0 for a in active};pmask={p:0 for p in pairs};tclass=[]
        for k,t in enumerate(triples):
            bit=1<<k
            for a in t:vmask[a]|=bit
            cls=0
            for p in itertools.combinations(t,2):pmask[p]|=bit;cls|=1<<eq[p]
            tclass.append(cls)
        requirements=[[pmask[p] for p in es] for es in edges];unions=[]
        for masks in requirements:
            u=0
            for m in masks:u|=m
            unions.append(u)
        conflicts=[vmask[a]|vmask[c]|vmask[d] for a,c,d in triples];nodes=0;failed=set()
        def choose(available,true,k):return (available&~conflicts[k])|(1<<k),true|tclass[k]
        def search(available,true):
            nonlocal nodes
            nodes+=1
            if nodes%128==1 and time.monotonic()>=deadline:raise TimeoutError
            while True:
                before=(available,true);branch=0;small=10**9
                # Zero pairs force their entire transported class false.
                for r,masks in enumerate(requirements):
                    istrue=(true>>r)&1
                    for m in masks:
                        q=m&available
                        if not q:
                            if istrue:return None
                            available&=~unions[r];break
                        if istrue:
                            n=q.bit_count()
                            if n==1:
                                k=q.bit_length()-1;available,true=choose(available,true,k)
                            elif n<small:small=n;branch=q
                for m in vmask.values():
                    q=m&available
                    if not q:return None
                    n=q.bit_count()
                    if n==1:
                        k=q.bit_length()-1;available,true=choose(available,true,k)
                    elif n<small:small=n;branch=q
                if (available,true)==before:break
            if not branch:return available
            key=(available,true)
            if key in failed:return None
            while branch:
                bit=branch&-branch;branch-=bit;k=bit.bit_length()-1;a,t=choose(available,true,k);result=search(a,t)
                if result is not None:return result
            if len(failed)<200000:failed.add(key)
            return None
        tick=time.monotonic()
        try:answer=search((1<<len(triples))-1,0);status='SAT' if answer is not None else 'UNSAT'
        except TimeoutError:answer=None;status='UNKNOWN'
        r=dict(status=status,inactive=list(inactive),triples=len(triples),pair_classes=len(edges),nodes=nodes,seconds=time.monotonic()-tick)
        if answer is not None:
            blocks=[list(t) for k,t in enumerate(triples) if (answer>>k)&1];label={a:k for k,t in enumerate(blocks) for a in t};assert len(blocks)==27 and len(label)==81
            assert all((label[a]==label[c])==(label[f[a]]==label[f[c]]) for f in maps for a,c in itertools.combinations(sorted(set(f)&set(active)),2));r['blocks']=blocks;return r
        results.append(r)
        if status=='UNKNOWN' or time.monotonic()>=deadline:return dict(status='UNKNOWN',choices=results)
    return dict(status='UNSAT' if all(r['status']=='UNSAT' for r in results) else 'UNKNOWN',choices=results)
if __name__=='__main__':
    from rt1065_screen import getmaps
    clock('exact_cover_start');hits=read(R/'MAPS1065.json');rows=[]
    for removed in [[],[0],[10],[17],[0,10],[0,17],[10,17]]:
        r=exact3(getmaps([h for k,h in enumerate(hits) if k not in removed]),90);rows.append(dict(removed=removed,result=r));write(R/'EXACT3_FOLLOWUP1065.json',dict(rows=rows));print(removed,r['status'],flush=True)
    clock('exact_cover_checkpoint')
