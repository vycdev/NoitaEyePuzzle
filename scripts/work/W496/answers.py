"""Minimum answer counts for the frozen projection and separate hindsight menus."""
from nodes import NODES
from curve import packed
from transfer import ORDER,OUT,t,perf_counter
from study import combinations,union
from replay import read,np
from minimal import clean,prove,packing,milp,Bounds,LinearConstraint


def optimize(m,edges,target):
    # A weaker test never helps if a stronger one is available at unit cost.
    labels={m[e]:e for e in edges if m[e]}
    masks=[]
    for z in sorted(labels,key=int.bit_count,reverse=True):
        if not any(z&x==z for x in masks):
            masks.append(z)
    suffix=[0]*(len(masks)+1)
    for i in reversed(range(len(masks))):
        suffix[i]=suffix[i+1]|masks[i]
    out=dict(available=len(edges),maximal=len(masks),ceiling=suffix[0].bit_count())
    if out['ceiling']<target:
        return dict(out,status='impossible')
    greedy=[]
    v=0
    while v.bit_count()<target:
        best=max(masks,key=lambda x:(x|v).bit_count())
        v|=best
        greedy.append(best)
    visits=0
    def search(i,z,k):
        nonlocal visits
        visits+=1
        if visits>2000000:
            raise TimeoutError
        gap=target-z.bit_count()
        if gap<=0:
            return []
        if not k or (z|suffix[i]).bit_count()<target:
            return None
        # The k largest marginal gains upper bound the attainable union.
        largest=[0]*k
        for x in masks[i:]:
            delta=(x&~z).bit_count()
            if delta>largest[0]:
                largest[0]=delta
                largest.sort()
                if sum(largest)>=gap:
                    break
        if sum(largest)<gap:
            return None
        for j in range(i,len(masks)):
            if masks[j].bit_count()*k<gap:
                break
            nxt=masks[j]|z
            if nxt==z:
                continue
            tail=search(j+1,nxt,k-1)
            if tail is not None:
                return [masks[j]]+tail
        return None
    status='exact'
    choice=greedy
    lo=len(greedy)
    for k in range(1,len(greedy)):
        try:
            ans=search(0,0,k)
        except TimeoutError:
            status='cap'
            lo=k
            break
        if ans is not None:
            choice=ans
            lo=k
            break
    return dict(out,status=status,visits=visits,lo=lo,hi=len(choice),
                score=union(choice).bit_count(),pairs=[labels[v] for v in choice])


def fixed(clauses):
    cs=clean(clauses)
    matrix=np.zeros((len(cs),66))
    for j,c in enumerate(cs):
        matrix[j,list(c)]=1
    ones=np.ones(66)
    res=milp(ones,integrality=ones,bounds=Bounds(0,1),
             constraints=LinearConstraint(matrix,1,np.inf),
             options=dict(time_limit=90,threads=1,mip_rel_gap=0))
    assert res.success
    s=set(np.flatnonzero(res.x>.5).tolist())
    assert all(c&s for c in clauses)
    proof,calls=prove(cs,len(s))
    return dict(proof=proof,calls=calls,pack=packing(cs),chosen=sorted(s),
                constraints=[sorted(c) for c in cs])


def main():
    start=perf_counter()
    edges=list(combinations(sorted(NODES),2))
    fixed_pairs=list(combinations(sorted(ORDER[:12]),2))
    records=[]
    clauses={}
    for which in ['train','test']:
        cs=set()
        for r in t.load(OUT/(which+'.json'))['records']:
            _,src,rows=read(r['index'])
            m=packed(src,rows)
            target=(9*len(rows)+9)//10
            a,b=np.array(fixed_pairs).T
            bad=(src[a]==src[b])!=(rows[:,a]==rows[:,b])
            assert int(bad.any(axis=1).sum())==r['kills']
            cs.update(frozenset(np.flatnonzero(v).tolist()) for v in bad if v.any())
            out=dict(rune=r['rune'],D=len(rows))
            for mode in ['all','equal']:
                def eligible(es):
                    return [e for e in es if mode=='all' or src[e[0]]==src[e[1]]]
                small=eligible(combinations(r['reduction'],2))
                # Brute-force sizes through 3 on the eight cells. Compare
                # feasibility at the exact best and one higher.
                for k in range(1,min(3,len(small))+1):
                    hit=max(union(m[e] for e in s).bit_count() for s in combinations(small,k))
                    if hit:
                        assert optimize(m,small,hit)['hi']<=k
                    assert optimize(m,small,hit+1).get('lo',k+1)>k
                q=optimize(m,eligible(edges),target)
                if 'pairs' in q:
                    count=sum(any((src[i]==src[j])!=(row[i]==row[j]) for i,j in q['pairs'])
                              for row in rows.tolist())
                    assert count==q['score']>=target
                out[mode]=q
            print(r['rune'],out['all'].get('hi'),out['equal'].get('hi'),flush=True)
            records.append(out)
        clauses[which]=cs
    clauses['both']=clauses['train']|clauses['test']
    summaries={k:fixed(v) for k,v in clauses.items()}
    t.save(OUT/'answers.json',dict(records=records,fixed=summaries,pairs=fixed_pairs,
                                   seconds=perf_counter()-start))


if __name__=='__main__':
    main()
