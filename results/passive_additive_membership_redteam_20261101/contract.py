"""Independent finite event-contract audit and tiny exact law oracle.

Frozen before science. No historical domain helpers or answers. Not a repair.
"""
from fractions import Fraction as F
from itertools import permutations,product

def check():
    import engine_a,engine_b
    events=0;mass_checks=0;noninjective=[]
    for n,a in [(5,3),(83,27),(83,30)]:
        increments=[(3+11*s)%(n-1)+1 for s in range(a)]
        assert len(set(increments))==a and 0 not in increments
        for name in ['id','cube']:
            rho={q:q if name=='id' else (q**3+7)%n for q in range(n)}
            assert len(set(rho.values()))==n
            for law in ['ADD','SWAP']:
                c=dict(n=n,a=a,name=name,prior='distinct',law=law)
                for mode in ['normal','suppress','global12']:
                    for q in range(n):
                        for source in range(a):
                            # Independently compose literal source-index maps;
                            # physical labels are obtained only AFTER addition.
                            s=({1:2,2:1}.get(source,source) if mode=='global12' else source)
                            b=({1:2,2:1}.get(s,s) if law=='SWAP' and q==increments[0] and mode!='suppress' else s)
                            coordinate=(q+increments[b])%n;label=rho[coordinate]
                            ai=engine_a.index(q,source,c,increments,mode)
                            actual=(q+engine_a.recipe(c)[0][ai])%n
                            assert actual==coordinate and engine_a.recipe(c)[1][actual]==label
                            bo=engine_b.edge_owner(c,q,coordinate,engine_b.declarations(c)[0],mode)
                            assert bo==source and engine_b.declarations(c)[1][coordinate]==label
                            events+=1
                    # Derive every pi mass algebraically, not from summary changes.
                    z=a*(a+1)//2;pi=[F(a-j,z) for j in range(a)]
                    for q in range(n):
                        for b in range(a):
                            owner=b
                            if law=='SWAP' and mode!='suppress' and q==increments[0]:owner={1:2,2:1}.get(owner,owner)
                            if mode=='global12':owner={1:2,2:1}.get(owner,owner)
                            assert engine_b.edge_owner(c,q,(q+increments[b])%n,engine_b.declarations(c)[0],mode)==owner
                            assert pi[owner]>0;mass_checks+=1
        q=increments[0];v=(q+increments[2]-increments[1])%n
        assert v!=q and (q+increments[2])%n==(v+increments[1])%n
        noninjective.append(dict(n=n,a=a,states=[q,v],output_coordinate=(q+increments[2])%n))
    tiny=[]
    for perm in permutations(range(3)):
        for prior in ['uniform','tied','distinct']:
            weights={'uniform':[1,1,1],'tied':[2,1,1],'distinct':[3,2,1]}[prior];pi=[F(w,sum(weights)) for w in weights]
            h=[{},{}]
            for word in [w for k in range(4) for w in product(range(3),repeat=k)]:
                for variant in range(2):
                    q=0;wire=[];p=F(1)
                    for s in word:
                        b=perm[s] if variant and q==4 else s;q=(q+[4,3,2][b])%5;wire.append(q);p*=pi[s]
                    key=tuple(wire);h[variant][key]=h[variant].get(key,F(0))+p
            union=set(h[0])|set(h[1]);equal=not sum(h[0].get(w,F(0))!=h[1].get(w,F(0)) for w in union)
            preserves=all(pi[s]==pi[perm[s]] for s in range(3));assert equal==preserves
            tiny.append(dict(permutation=list(perm),prior=prior,equal=equal))
    return dict(status='PASS',event_contracts=events,rational_owner_checks=mass_checks,noninjective_witnesses=noninjective,tiny_source_words=720,tiny_physical_traces=1440,tiny_cases=tiny)
