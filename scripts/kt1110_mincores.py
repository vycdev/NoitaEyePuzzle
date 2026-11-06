"""Post-sweep proof analysis: physical minimality of single-glyph cores.

These constructed keys satisfy only the retained core facts. They are not Eye
plaintexts, do not reproduce the full Eye packet, and give no recovery credit.
"""
from kt1110_synthetic import *
def dynamics(M):
    # A card at p moves to U_c^-1(p)=C^-1(tau_c(p)).
    n=M['n'];out=[[(p-1)%n for p in range(n)]]
    for x,y in M['edges']:out.append([((y if p==x else x if p==y else p)-1)%n for p in range(n)])
    return out

def viability(M,facts,h,lengths):
    n=M['n'];inv={p:a for a,p in enumerate(M['bank'])};F=dynamics(M);reps={c:h.index(c) for c in set(h)};common=(1<<n)-1;tables={}
    for b in sorted({v[0] for v in facts}):
        times={v[1] for v in facts if v[0]==b};T=max(times)+1;V=[0]*(T+1);V[T]=(1<<n)-1
        for t in range(T-1,-1,-1):
            keep=0
            for p in range(n):
                cs=[h[inv[p]]] if t in times and p in inv else [] if t in times else reps
                if any(V[t+1]&(1<<F[c][p]) for c in cs):keep|=1<<p
            V[t]=keep
        common&=V[0];tables[b]=(times,V)
    return common,tables

def witness(M,facts,h,lengths):
    common,tables=viability(M,facts,h,lengths)
    if not common:return None
    s=(common&-common).bit_length()-1;g=facts[0][2] if facts else 0;deck=list(range(M['n']));deck[s],deck[g]=deck[g],deck[s]
    F=dynamics(M);inv={p:a for a,p in enumerate(M['bank'])};reps={c:h.index(c) for c in set(h)};texts=[[0]*L for L in lengths]
    for b,(times,V) in tables.items():
        p=s
        for t in range(len(V)-1):
            if t in times:a=inv[p];c=h[a]
            else:c=next(c for c in reps if V[t+1]&(1<<F[c][p]));a=reps[c]
            assert V[t+1]&(1<<F[c][p]);texts[b][t]=a;p=F[c][p]
    ct=encrypt(M,texts,deck,h);assert all(ct[b][t]==g for b,t,g in facts)
    return dict(initial_glyph_site=s,naming=deck,h=h,plaintext=texts,ciphertext_sha256=hashlib.sha256(json.dumps(ct,sort_keys=True).encode()).hexdigest(),scope='Only retained core facts match; all other Eye cells are unconstrained. Not an Eye decode or recovery output.')

def tiny_controls():
    rows=[]
    for case in range(12):
        n=4 if case%2==0 else 5;A=2 if n==4 else 3;lengths=[2,3];M=model(n=n,A=A,m=1,s=case%n,edges=[(0,1),(2,3)]);rng=random.Random(1110339000+case);h=[rng.randrange(3) for _ in range(A)]
        facts=[[0,case%2,0],[1,case%3,0]]
        if case%3==0:facts.append([1,(case+1)%3,0])
        expected=set();count=0
        sources=[list(itertools.product(range(A),repeat=L)) for L in lengths]
        for deck in itertools.permutations(range(n)):
            for text in itertools.product(*sources):
                ct=encrypt(M,text,deck,h)
                if all(ct[b][t]==g for b,t,g in facts):expected.add(deck.index(0));count+=1
        possible,_=viability(M,facts,h,lengths);assert possible==sum(1<<p for p in expected),(case,possible,expected)
        w=witness(M,facts,h,lengths);assert (w is not None)==bool(expected)
        rows.append(dict(case=case,seed=1110339000+case,n=n,A=A,all_namings=math.factorial(n),all_sources=A**sum(lengths),physical_witnesses=count,initial_sites=sorted(expected),exact=True))
    return rows

def main():
    clock('stage3_minimal_core_supplement_before');source=read(G/'sweep/certificate_checks.json');members={v['uid']:v for v in read(G/'sweep_members.json')};candidates=[v for v in source if v['packet']=='Eye' and v['arm']=='U' and v['certificate']['kind']=='intersection']
    write(R/'MINCORE_FREEZE1110.json',dict(scope='Post-sweep certificate minimization only. No new geometry, actual-input legality call, model selection, language scoring or full Eye key fit. Existing sealed single-glyph unary intersection cores only.',candidate_ids=[v['id'] for v in candidates],source=pin(G/'sweep/certificate_checks.json'),algorithm='For each single deletion, try32fixed balanced letter maps; exact single-card backward DP computes all viable common initial sites. Construct full legal decks/source strings and independently reencrypt only the retained facts. Full core is impossible by its empty unary-origin intersection. Certify physical deletion-minimality only when every deletion has a complete physical witness.',h_menu='h[a]=a%K, followed by31balanced shuffles with seeds1110330001..1110330031; fixed before witness attempts.',time_cap_seconds=300,source_code=pin(Path(__file__)),owner_gate_credit=0,Eye_decode_calls=0))
    checkpoint('freeze higher-order core proof analysis without a new Eye sweep')
    checks=tiny_controls();start=time.monotonic();done=[];certified=[];unknown=[]
    for row in candidates:
        if time.monotonic()-start>300:unknown.append(dict(id=row['id'],reason='300second proof-analysis cap'));continue
        M=members[row['id']]['model'];facts=row['certificate']['facts'];sets=list(map(int,row['certificate']['sets']));acc=(1<<83)-1
        for v in sets:acc&=v
        assert not acc and len({v[2] for v in facts})==1
        base=[a%M['K'] for a in range(M['A'])];menu=[base]
        for j in range(1,32):h=base[:];random.Random(1110330000+j).shuffle(h);menu.append(h)
        assert witness(M,facts,base,L) is None
        proofs=[];fail=[]
        for removed in facts:
            retained=[f for f in facts if f is not removed];found=None;selected=None
            for j,h in enumerate(menu):
                found=witness(M,retained,h,L)
                if found is not None:selected=j;break
            if found is None:fail.append(removed);continue
            ct=encrypt(M,found['plaintext'],found['naming'],found['h']);assert ct[removed[0]][removed[1]]!=removed[2]
            proofs.append(dict(removed_fact=removed,retained_facts=retained,menu_index=selected,witness=found))
        result=dict(id=row['id'],model=M,facts=facts,unary_origin_sets=row['certificate']['sets'],all_single_deletions_witnessed=not fail,deletions=proofs,unknown_deletions=fail)
        path=G/f'sweep/mincores/core_{row["id"]}.json';write(path,result);done.append(dict(id=row['id'],facts=facts,physical_minimal=not fail,artifact=pin(path)))
        (certified if not fail else unknown).append(done[-1])
    groups={}
    for r in certified:
        key=tuple(sorted(tuple(f) for f in r['facts']));groups.setdefault(key,[]).append(r)
    write(G/'sweep/mincores/atlas.json',dict(certified=certified,unknown=unknown,groups=[dict(facts=[list(f) for f in key],members=[v['id'] for v in vals],first_proof=vals[0]['artifact']) for key,vals in groups.items()]))
    write(R/'MINCORE_ATLAS1110.json',dict(status='COMPLETE_WITH_EXPLICIT_UNKNOWN_MINIMALITY' if unknown else 'COMPLETE',tiny_controls=checks,candidates=len(candidates),certified_member_cores=len(certified),certified_distinct_fact_types=len(groups),unknown=len(unknown),physically_deletion_minimal=True,full_atlas=pin(G/'sweep/mincores/atlas.json'),examples=[dict(facts=[list(f) for f in key],members=len(vals),proof=vals[0]['artifact']) for key,vals in list(groups.items())[:12]],comparison='Every certified core has>=3facts, so none equals a pair core in the explicit1104/1107atlases. This is newly recorded proof coverage, not a new independent ciphertext feature or exhaustive comparison with every implicit historical contradiction.',no_new_Eye_legality_sweep=True,no_Eye_decode=True,owner_gate_credit=0))
    clock('stage3_minimal_core_supplement_complete',candidates=len(candidates),certified=len(certified),distinct=len(groups),unknown=len(unknown));checkpoint('certify physical minimality of higher-order Eye cores with full deletion witnesses')
if __name__=='__main__':main()
