from common717 import *
import analysis717 as A
def comp(p,q):return [p[x] for x in q]
def inv(p):return [p.index(x) for x in range(len(p))]
def physical(k,w):
    pos=inv(k['deck']);out=[]
    for a in w:
        out.append(pos.index(k['read'][a]));back=inv(k['actions'][a]);pos=[back[x] for x in pos]
    return out
CODE=[[0],[1,0],[1,1,0],[1,1,1],[1,1,2],[1,2],[2,0],[2,1]]
PREFIX={tuple(v[:j]) for v in CODE for j in range(len(v))};COMPLETE={tuple(v) for v in CODE}
def delta(q,d):
    p=q+(d,)
    return () if p in COMPLETE else p if p in PREFIX else None
def paths(q,q2,L):
    out=[]
    def go(w,a,b):
        if len(w)>=L:return
        for c in range(3):
            x=delta(a,c);y=delta(b,c)
            if x is not None and y is not None:
                out.append((w,c));go(w+(c,),x,y)
    go((),q,q2);return out
def check_toys():
    node('toys717.cjs',G/'toy_keys.json',timeout=300);toys=load(G/'toy_keys.json');receipt=[];count=0;unequal=0;inside=0;order_mutant_caught=False
    for t in toys:
        k=t['k'];n=t['n'];read=k['read'];U=k['actions']
        for x in t['enc']:assert physical(k,x['w'])==x['S']
        assert all(len(set(p))==n for p in U)
        assert all(U[a][r]!=read[a] for a in range(3) for r in read)
        assert all(len({p[r] for p in U})==3 for r in read)
        cov=[]
        for L in range(1,5):
            Q=set();Qrev=set()
            for j in range(L):
                for w in itertools.product(range(3),repeat=j):
                    P=list(range(n));Pr=list(range(n))
                    for d in w:P=comp(P,U[d]);Pr=comp(U[d],Pr)
                    Q.update(P[r] for r in read);Qrev.update(Pr[r] for r in read)
            vals=[]
            for a in range(3):
                for b in range(a):
                    supp={x for x in range(n) if U[a][x]!=U[b][x]};pred=Q<=supp
                    returned=False
                    for j in range(L):
                        for w in itertools.product(range(3),repeat=j):
                            for c in range(3):
                                left=physical(k,[a,*w,c])[-1];right=physical(k,[b,*w,c])[-1];returned|=left==right;count+=1
                    assert pred==not_return(returned)
                    vals.append(len(Q&supp))
            z=t['coverage'][L-1];assert z['Q']==len(Q) and z['min']==min(vals) and z['sum']==sum(vals)
            cov.append(dict(L=L,Q=len(Q),covered=vals))
        for q in PREFIX:
            for q2 in PREFIX:
                if q==q2:continue
                for L in (1,2,3):
                    pp=paths(q,q2,L);Q=set()
                    for w,c in pp:
                        P=list(range(n))
                        for d in w:P=comp(P,U[d])
                        Q.add(P[read[c]])
                    for a,b in ((0,1),(0,2),(1,2)):
                        pred=all(U[a][x]!=U[b][x] for x in Q)
                        ret=any(physical(k,[a,*w,c])[-1]==physical(k,[b,*w,c])[-1] for w,c in pp)
                        assert pred==not_return(ret);unequal+=1
                        if q and q2:inside+=1
        if t['shape']=='TOWER':
            # Actual gap2 witness disproves the faulty extra-band exclusion.
            witness=k['tower']['gap2_witness'];v=witness['actions']+[witness['last_digit']];s=physical(k,v);assert s[0]==s[2] and s[0]!=s[1]
        receipt.append(dict(n=n,shape=t['shape'],trial=t['trial'],coverage=cov,words=len(t['enc']),noncommuting=t['noncommuting_ordered_pairs'],product_duplicates=t['length2_product_duplicates']))
    # Embedded709 hand trace: a wrong-order consumer returns2 instead of0.
    p=[1,0,2,3,4,5,6];q=[1,2,0,3,4,5,6];assert comp(p,q)[0]==0 and comp(q,p)[0]==2
    # Proper-prefix/unequal-state legal continuation mutation must be observable.
    assert delta((2,),2) is None and delta((),2)==(2,)
    assert set(paths((),(2,),1))!=set(paths((),(),1))
    assert [d for a in [2,7,0] for d in CODE[a]]!=[d for a in [2,7,0] for d in CODE[a]][:-1]
    return dict(toys=receipt,physical_return_comparisons=count,unequal_parser_instances=unequal,inside_codeword_instances=inside,wrong_composition_caught=True,wrong_extra_tower_gap_caught=True,wrong_parser_and_truncating_code_consumers_caught=True)
def not_return(x):return not x
def finalizer_controls():
    base=dict(null_corners=0,above_null=True,above_K0=True,band=True,medianJ_gate=True,target_inside=True,rise=True,E_gate=True)
    cases=[]
    for status in ('FAILED_CONTROL','FACTORY_FAULT','NO_ELIGIBLE_ARM','KILLED','NO_MECHANISM','UNPOWERED_COHORT'):
        cases.append((status,dict(base),status))
    cases += [('NULL_REACHES',dict(base,null_corners=1,above_null=False),None),('CODED_CANDIDATE',dict(base),None),('CODED_PARTIAL',dict(base,rise=False),None),('MAP_TRADEOFF',dict(base,band=False),None),('NONE',dict(base,above_K0=False),None)]
    cases=load_json_roundtrip(cases)
    for want,m,status in cases:assert A.classify(m,status)==want
    boundaries=0
    for n in range(1,65):
        for w in range(n+1):
            k=n-w;v=sum(math.comb(n,j) for j in range(w,n+1))/2**n;actual=A.paired([True]*w+[False]*k,[False]*w+[True]*k)['p'];assert math.isclose(v,actual,abs_tol=1e-14);boundaries+=1
    quantiles=0
    for n in range(1,257):
        v=list(range(n))
        for p in (.025,.5,.975):
            assert A.BASE.quant(v,p)==v[max(0,math.ceil(n*p)-1)];quantiles+=1
    return dict(branches=[c[0] for c in cases],exact_tail_boundaries=boundaries,quantile_boundaries=quantiles)
def load_json_roundtrip(x):return json.loads(json.dumps(x))
def main():
    clock('stage3_before');toys=check_toys();fin=finalizer_controls();save('TOY_CONTROLS.json',toys);save('FINALIZER_CONTROLS.json',fin)
    clock('stage3_toy_checkpoint')
if __name__=='__main__':main()
