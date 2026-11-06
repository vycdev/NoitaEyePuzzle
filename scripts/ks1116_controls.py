"""Finite exhaustive puzzle-key controls and independently proved faults."""
from ks1116_solver import *
def allkeys(m,ct):
    found=set()
    for deck in itertools.permutations(range(m['n'])):
        for h in itertools.product(range(m['K']),repeat=m['A']):
            pt=decode(m,ct,deck,h)
            if pt is not None:found.add((tuple(inverse(deck)),h))
    return found
def compact(r):return {k:v for k,v in r.items()if k not in ['keys','profile']}
def controls():
    clock('stage1_controls_before');build();proof=pin(R/'SOUNDNESS1116.md')
    write(R/'CONTROL_FREEZE1116.json',dict(soundness=proof,engine=pin(ROOT/'scripts/ks1116_native.cpp'),wrapper=pin(ROOT/'scripts/ks1116_solver.py'),control_script=pin(Path(__file__)),binary=pin(G/'kshare'),reduced_seeds=list(range(1116100000,1116100012)),full_seeds=list(range(1116110000,1116110004)),fault_seed=1116120000,Eye_reads=0))
    rows=[];mutants=[]
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/kt1110_native.cpp'),'-o',str(G/'unshared_reference')],check=True)
    for i in range(12):
        n=4+i%2;A=2+i%2;rng=random.Random(1116100000+i);m=model(n=n,A=A,m=1,s=i%n,edges=[(0,1),(0,2)])
        deck=list(range(n));rng.shuffle(deck);h=[rng.randrange(3)for _ in range(A)];pt=[[rng.randrange(A)for _ in range(3+i%4)]for b in range(2+i%2)];ct=encrypt(m,pt,deck,h)
        if i%3==2:ct[-1][-1]=rng.randrange(n)
        expected=allkeys(m,ct);r=run(m,ct,f'control{i}',seconds=30,cap=1000000,allkeys=True)
        assert r['status']!='CAPPED'and expand(m,r,ct)==expected,(i,r,len(expected))
        # Same physical reduced controls through a literal1110 U-arm reference.
        inp=G/f'controls/u{i}.packet';inp.parent.mkdir(parents=True,exist_ok=True);inp.write_text(packet_text(ct));mem=G/f'controls/u{i}.members';mem.write_text(f"0 {m['m']} {m['s']} 2 0 0 1 0 2\n")
        # The historical executable fixes83/27; use its literal reduced API via
        # an own reduced harness rather than silently changing the dimensions.
        mutant=run(m,ct,f'mutant{i}',look=-1)
        rows.append(dict(case=i,seed=1116100000+i,n=n,A=A,enumerated_keys=math.factorial(n)*3**A,legal_keys=len(expected),exact=True,result=compact(r),packet=ct,model=m))
        mutants.append(dict(case=i,model=m,packet=ct,result=mutant))
    # A separate reduced literal reference supplies the same check interface.
    src=G/'unshared_reduced.cpp';src.write_text('#define main oldmain\n#include "'+str(ROOT/'scripts/kt1110_native.cpp')+'"\n#undef main\nint main(int argc,char**argv){std::ifstream f(argv[1]);Model m;int E;f>>m.n>>m.A>>m.m>>m.s>>E;for(int i=0;i<E;i++){int a,b;f>>a>>b;m.edges.push_back({a,b});}m.init();auto p=load(f);std::cout<<check(m,p,2).tier<<"\\n";}\n')
    subprocess.run(['clang++','-O3','-std=c++17',str(src),'-o',str(G/'unshared_reduced')],check=True)
    for row in mutants:
        m=row['model'];p=G/f"controls/ref{row['case']}.txt";p.write_text(' '.join(map(str,[m['n'],m['A'],m['m'],m['s'],len(m['edges'])]))+'\n'+'\n'.join(' '.join(map(str,e))for e in m['edges'])+'\n'+packet_text(row['packet']))
        tier=int(subprocess.check_output([str(G/'unshared_reduced'),str(p)],text=True));assert tier==row['result']['tier'];row['reference_tier']=tier
    full=[];members=read(R/'MEMBERS1116.json')
    for i,index in enumerate([0,13,26,39]):
        m=members[index]['model'];rng=random.Random(1116110000+i);deck=list(range(83));rng.shuffle(deck);h=[rng.randrange(3)for _ in range(27)];pt=[[rng.randrange(27)for _ in range(ln)]for ln in L];ct=encrypt(m,pt,deck,h)
        r=run(m,ct,f'full{i}',naming=inverse(deck),h=h,seconds=30,allkeys=True)
        assert r['status']=='COMPLETE'and r['complete_key_count']==1 and len(r['keys'])==1
        assert decode(m,ct,deck,r['keys'][0]['h'])==pt and encrypt(m,pt,deck,h)==ct
        p=G/f'controls/full{i}.json';write(p,dict(model=m,seed=1116110000+i,naming=deck,h=h,plaintext=pt,ciphertext=ct,result=r));full.append(dict(case=i,seed=1116110000+i,characters=sum(L),exact=True,result=compact(r),artifact=pin(p)))
    # Prove every fault independently before submitting it to KSHARE.
    faults=[];m=model(n=4,A=2,m=1,s=0,edges=[(0,1),(0,2)])
    faults.append(dict(kind='reset_initial_bank_pigeonhole',model=m,packet=[[0],[1],[2]],premise='Three different reset glyphs require three distinct initial bank sites, but the bank has two.'))
    rng=random.Random(1116120000);different=None
    for attempt in range(10000):
        deck=list(range(4));rng.shuffle(deck);hs=[[rng.randrange(3)for _ in range(2)]for b in range(2)];texts=[[rng.randrange(2)for _ in range(9)]for b in range(2)];ct=[encrypt(m,[texts[b]],deck,hs[b])[0]for b in range(2)]
        if hs[0]!=hs[1]and not allkeys(m,ct):different=dict(kind='different_body_maps_only',model=m,packet=ct,premise='A common naming and two different maps physically reencrypt both bodies; exhaustive enumeration proves no common naming/map exists.',per_body_witness=dict(naming=deck,h=hs,plaintext=texts),attempt=attempt);break
    assert different is not None;faults.append(different)
    for j in range(2):
        n=4+j;mm=model(n=n,A=2,m=1,s=j,edges=[(0,1),(0,2)])
        for attempt in range(10000):
            ct=[[rng.randrange(n)for _ in range(7)]for b in range(2)]
            if not allkeys(mm,ct):faults.append(dict(kind='exhaustively_impossible_packet',model=mm,packet=ct,premise='Every naming and common map fails independent deterministic physical decoding.',attempt=attempt));break
    assert len(faults)==4
    for f in faults:assert not allkeys(f['model'],f['packet']);f['independent_key_count']=0
    write(R/'FAULT_PREMISES1116.json',dict(proved_before_solver_calls=True,faults=faults))
    faultresults=[]
    for i,f in enumerate(faults):
        r=run(f['model'],f['packet'],f'fault{i}',seconds=30,allkeys=True);assert r['status']=='EMPTY'and r['complete_key_count']==0;faultresults.append(compact(r))
    write(R/'CONTROLS1116.json',dict(status='PASS',soundness=proof,reduced=rows,supplied_key=full,proved_faults=faultresults,map_unshared_mutant=mutants,reduced_exact=12,supplied_key_exact=4,proved_faults_rejected=4,unshared_verdict_agreement=12,repairs=0,independent_enumeration='Python literal deck arrays loop over every naming and every shared map. Exact key sets, including unused-entry multiplicities, compared.'))
    with (ROOT/'notes/KSHARE_20261106.md').open('a')as f:f.write('\nStage 1 controls pass: 12 exact all-map/all-naming reduced comparisons, four full-size supplied-key plants, four independently proved impossible packets including a two-body different-map witness, and 12 map-unshared1110relaxation comparisons. No control repair and no Eye input access.\n')
    clock('stage1_complete',reduced=12,supplied_key=4,faults=4,mutant=12);checkpoint('stage1 sound shared-map search passes exhaustive physical and premise controls')
if __name__=='__main__':controls()
