"""Complete reduced puzzle key fibres, independent faults and physical replay."""
from m98_1158_models import *
def main():
    clock('preplant_controls_start');rows=[]
    for index,(n,A) in enumerate([(5,2),(7,3),(5,3),(7,4),(11,3),(11,4)]):
        bank=tuple(range(A));r=random.Random(1158003000+index)
        for name in DESIGNS:
            keys,iv,masks=build_catalog(name,n,bank);P=2
            kid=[r.randrange(len(keys)) for _ in range(P)];pt=[[r.randrange(A) for _ in range(6)] for _ in range(2)]
            ct=[[transform(list(map(int,keys[kid[t%P]])),bank[a],n) for t,a in enumerate(row)] for row in pt]
            domains=[(1<<len(keys))-1]*P
            for row in ct:
                for t,g in enumerate(row):domains[t%P]&=masks[g]
            got=[{i for i in range(len(keys)) if domains[j]>>i&1} for j in range(P)]
            want=[]
            for j in range(P):
                good=set()
                for i,k in enumerate(keys):
                    image={transform(list(map(int,k)),x,n) for x in bank}
                    if all(g in image for row in ct for t,g in enumerate(row) if t%P==j):good.add(i)
                want.append(good)
            assert got==want and all(k in d for k,d in zip(kid,got))
            # The Cartesian product of exact independent phase fibres is the
            # complete global key set, not just one selected witness.
            # A specified different source pair cannot share one phase image.
            y=3%n;prod=[k for k in keys if transform(list(map(int,k)),0,n)==y and transform(list(map(int,k)),1,n)==y]
            assert not prod
            mutant=[-1,0,y];assert transform(mutant,0,n)==transform(mutant,1,n)==y
            fault_pt=[0,0,1];mutant_keys=[mutant,[-1,1,(y+1)%n]]
            mutant_ct=[transform(mutant_keys[t%2],a,n) for t,a in enumerate(fault_pt)]
            assert mutant_ct==[y,(y+1)%n,y] and all(a!=b for a,b in zip(mutant_ct,mutant_ct[1:]))
            rows.append(dict(packet=index,n=n,A=A,id=name,keys_per_phase=len(keys),exact_phase_key_counts=list(map(len,got)),complete_global_key_count=math.prod(map(len,got)),key_set_equal=True,fault='Different known source ranks at one phase forced to the same glyph: injectivity provesUNSAT.',mutant='Zero slope accepts the literal same-glyph pair; production excludesu=0.',fault_plaintext=fault_pt,mutant_ciphertext=mutant_ct,no_adjacent_doubles=True))
    opening,neq=union_geometry(copies=[]);neighbors=collections.defaultdict(set)
    for a,b in neq:neighbors[a].add(b);neighbors[b].add(a)
    for row in opening:
        for a,b in zip(row[:49],row[1:49]):neighbors[a].add(b);neighbors[b].add(a)
    opening_roots={r for row in opening for r in row[:49]};degree=max(len(neighbors[r]) for r in opening_roots);assert degree<27
    transports=[]
    for name in DESIGNS:
        for i,s,j,t,width in COPIES:
            assert all(phase(name,i,s+k)==phase(name,j,t+k) for k in range(width))
        key=key_draw(name,1158003100);r=random.Random(1158003101);pt=[[r.randrange(27) for _ in range(n)] for n in L];ct=encode(name,key,pt)
        assert ct==independent_encode(name,key,pt)
        transports.append(dict(id=name,full_supplied_key_characters=1027,all18copied_phase_alignments=True))
    # Exact small-law enumeration validates the conditional upper/lower logic.
    census=[]
    for seed in range(6):
        n,A=5,2;r=random.Random(1158003200+seed);maps=[(r.randrange(1,n),r.randrange(n)) for _ in range(3)];total=accepted=0
        for root,lx,ly,rx,ry in itertools.product(range(n),repeat=5):
            if lx==root or ly==lx or rx in (root,lx) or ry==rx:continue
            total+=1
            def accept(g,t):return any((maps[t][0]*a+maps[t][1])%n==g for a in range(A))
            accepted+=all(accept(g,t) for row in [[root,lx,ly],[root,rx,ry]] for t,g in enumerate(row))
        assert total==n*(n-1)**3*(n-2)
        # rootd0, leftd1, taild1, rightd2, taild1
        ub=(A/n)*(A/(n-1))**3*(A/(n-2));lb=(A/n)*((A-1)/n)**3*max(0,(A-2)/n)
        assert lb<=accepted/total<=ub+1e-14
        census.append(dict(seed=1158003200+seed,total=total,accepted=accepted,exact_probability=accepted/total,proved_upper=ub,proved_lower=lb))
    # Exact full support checks where finite enumeration is cheap.
    assert len(set(itertools.product(range(3),repeat=4)))==81
    assert len(set(itertools.product(range(2),repeat=6)))==64
    assert len({(a-b)%83 for a,b in itertools.product(range(27),repeat=2)})==53
    crt=0
    for u,v,s,t in itertools.product(range(1,7),range(7),range(1,11),range(11)):
        assert len({(u*a+v)%7+7*((s*a+t)%11) for a in range(27)})==27;crt+=1
    def mul(a,b):
        z=0
        while b:
            if b&1:z^=a
            b>>=1;a<<=1
            if a&128:a^=0x83
        return z
    field=0
    for u in range(1,128):
        permutation=[mul(u,x) for x in range(128)];assert len(set(permutation))==128
        for v in range(128):
            images=[]
            for a in range(27):
                y=permutation[a]^v;steps=1
                while y>=83:y=permutation[y]^v;steps+=1;assert steps<=128
                images.append(y)
            assert len(set(images))==27;field+=1
    write(R/'CONTROLS1158.json',dict(status='PASS',reduced_packets=rows,fault_and_mutant_per_design=True,physical=transports,opening_maximum_incident_restrictions=degree,opening_uniform_key_mass='1',conditional_law_census=census,support_censuses=dict(ternary81=81,sixbit64=64,difference_pairs=729,difference_labels=53,CRT_keys=crt,CRT_fixed_key_support=27,GF128_affine_cycle_walk_keys=field,GF128_fixed_key_support=27),code=pin(Path(__file__)),independence='Same executor; algebraic literal forward enumeration compared with packed membership intersections. Procedural separation is not an external blind review.'))
    clock('preplant_controls_complete',key_fibres=len(rows))
if __name__=='__main__':main()
