"""Independent cycle-combinatorics census and exhaustive tiny puzzle controls."""
from tc1154_models import *
from tc1154_runner import child,engine_source

@functools.lru_cache(None)
def coefficient(n,d):
    # Split by the actual cycle containing the least element. This differs
    # from the original unsigned-Stirling insertion recurrence.
    if n==0:return int(d==0)
    if d<0:return 0
    total=coefficient(n-1,d)
    for length in range(2,min(n,d+1)+1):
        total+=math.comb(n-1,length-1)*math.factorial(length-1)*coefficient(n-length,d-length+1)
    return total

def ball_count(n,r):return sum(coefficient(n,d) for d in range(0,r+1,2))
def legal_count(n,a,r):
    B=ball_count(n,r);F=ball_count(n-1,r);assert (B-F)%(n-1)==0
    return B-a*((B-F)//(n-1))

def recount():
    clock('stage1_recount_before');old={};defs('scripts/kc1152_k0count.py',['ball','allowed'],old)
    rows=[];canonical=0;permutations=0
    for n in range(3,9):
        a=max(1,n//3);rs=banks(n,a);t=(rs[-1]-1)%n;assert t not in rs
        bins=collections.Counter();lbins=collections.Counter()
        for pp in itertools.permutations(range(n)):
            p=list(pp);d=defect(p);bins[d]+=1;permutations+=1
            tape=canonical_tape(p);assert len(tape)==d;canonical+=1
            assert all(u<v for u,v in tape) and all(tape[k][1]<tape[k+1][1] for k in range(len(tape)-1))
            if p.index(t) not in rs:lbins[d]+=1
        for radius in (4,6):
            B=sum(v for d,v in bins.items() if d<=radius and d%2==0)
            good=sum(v for d,v in lbins.items() if d<=radius and d%2==0)
            assert B==ball_count(n,radius)==old['ball'](n,radius)
            assert good==legal_count(n,a,radius)==old['allowed'](n,a,radius)
            rows.append(dict(n=n,a=a,radius=radius,endpoints=B,legal_endpoints=good,agreement=True))
    historical=read(ROOT/'results/k0count_1152_20261106/COUNT_SUPPLEMENT1152.json')['reports'];full=[]
    for radius in (4,6):
        count=legal_count(83,27,radius);M=count**26;N=M*math.factorial(83)
        e49=math.log10(N)+49*math.log10(27/83);e1027=math.log10(N)+1027*math.log10(27/83)
        prior=next(r for r in historical if r['label']==f'TC_m{radius}_FIXEDFRAME_T0ID_FREE')
        assert prior['N']==N and prior['mechanical_count']==M
        assert abs(prior['expected_random_alias_classes1027']['log10']-e1027)<1e-10
        full.append(dict(radius=radius,allowed_endpoints_per_letter=count,mechanical_count=M,paid_keys=N,paid_bits=math.log2(N),log10_E49=e49,log10_Eclasses1027=e1027,classification='IDENTIFIABLE' if e49>=0 and e1027<=-6 else 'PAD_LIKE',agreement=True))
    assert full[0]['classification']=='IDENTIFIABLE' and full[1]['classification']=='PAD_LIKE'
    write(R/'RECOUNT1154.json',dict(status='PASS',independent_method='Least-element cycle-length decomposition, not the kc1152 insertion recurrence.',reduced_packets=6,reduced_radius_comparisons=12,permutations=permutations,canonical_factorizations=canonical,rows=rows,full=full,historical_pins=[pin(ROOT/p) for p in ['scripts/kc1152_k0count.py','scripts/kc1152_models.py','scripts/m96_1141_countgate.py','results/k0count_1152_20261106/COUNT_SUPPLEMENT1152.json']]))
    clock('stage1_recount_checkpoint',agreements=12,permutations=permutations)

def signature(k):return (tuple(map(tuple,k['T'])),tuple(k['q']))

def exhaustive(ct,crib,n,a):
    identity=list(range(n));rs=banks(n,a);actions=[]
    for p in itertools.permutations(range(n)):
        p=list(p)
        if legal([identity,p],n,a):actions.append(p)
    out=set();tuples=0
    for T1 in actions:
        T=[identity,T1];P=pulls(T,n)
        for q in itertools.permutations(range(n)):
            tuples+=1;pt=decode(ct,P,list(q),n,a)
            if pt is None:continue
            if any(t<len(c) and c[t] is not None and x!=c[t] for row,c in zip(pt,crib) for t,x in enumerate(row)):continue
            assert physical(pt,T,list(q),n,a)==ct
            out.add((tuple(map(tuple,T)),tuple(q)))
    return out,tuples

def controls(engine='tc1154_solver.py',tag='v4'):
    clock('stage1_decoder_controls_before');rows=[]
    for i,(n,mode) in enumerate([(4,'full'),(4,'none'),(5,'full'),(5,'two'),(6,'full'),(6,'full')]):
        key=uniform_key(1154000100+i,n,2);pt=[[0]*n,[1]+[0]*n,[0,1,1,0,1,0]*2]
        ct=encode(pt,pulls(key['T'],n),key['q'],n,2);assert physical(pt,key['T'],key['q'],n,2)==ct
        crib=pt if mode=='full' else [row[:2] if mode=='two' else [] for row in pt]
        expected,tuples=exhaustive(ct,crib,n,2)
        ip=G/f'inputs/control_{tag}_{i}.json';op=G/f'outputs/control_{tag}_{i}.json'
        write(ip,dict(ciphertext=ct,crib=crib,n=n,a=2,cap=90,enumerate_all=True))
        got,receipt=child(engine,[ip,op],95,op,f'control_{tag}_{i}')
        assert got['status']=='SAT' and got.get('complete') and set(map(signature,got['keys']))==expected,(i,len(expected),got['status'])
        rows.append(dict(case=i,n=n,crib=mode,exhaustive_key_tuples=tuples,legal_solutions=len(expected),seconds=got['seconds'],nodes=got['nodes'],input=pin(ip),output=pin(op)))
        print('CONTROL',i,len(expected),got['seconds'],flush=True)
    faults=[]
    tests=[dict(name='reset_same_letter_two_glyphs',ciphertext=[[0],[1]],crib=[[0],[0]],premise='At reset, both source0 emissions read the same initial card at reader0. Different observed glyphs are impossible.'),dict(name='adjacent_equal_glyphs',ciphertext=[[0,0]],crib=[[1,1]],premise='After letter a, every next reader r emits initial-card site S(Ta(r)); the exact no-double constraint excludes equality to reader[a].')]
    for i,case in enumerate(tests):
        ip=G/f'inputs/fault_{tag}_{i}.json';op=G/f'outputs/fault_{tag}_{i}.json';write(ip,dict(n=5,a=2,cap=10,**case))
        r,_=child(engine,[ip,op],12,op,f'fault_{tag}_{i}');assert r['status']=='UNSAT'
        faults.append(dict(name=case['name'],premise=case['premise'],status=r['status'],seconds=r['seconds']))
    # Independent literal mutant witness: this even 3-cycle makes source11
    # emit glyph2 twice. Naming swaps glyph0 and2 to match fault ciphertext00.
    T=[list(range(5)),[2,0,1,3,4]];q=[2,1,0,3,4]
    assert defect(T[1])==2 and not legal(T,5,2) and legal(T,5,2,disabled=True)
    assert physical([[1,1]],T,q,5,2)==[[0,0]]
    ip=G/f'inputs/mutant_{tag}.json';op=G/f'outputs/mutant_{tag}.json';write(ip,dict(n=5,a=2,cap=10,ciphertext=[[0,0]],crib=[[1,1]],disable_no_double=True))
    mutant,_=child(engine,[ip,op],12,op,f'mutant_{tag}');assert mutant['status']=='SAT'
    write(R/'CONTROLS1154.json',dict(status='PASS',packets=rows,exhaustive_key_tuples=sum(r['exhaustive_key_tuples'] for r in rows),faults=faults,development_cap_preserved=dict(path='generated/tc1154/outputs/control5.json',n=6,crib='none',status='CAPPED',cap=90,not_a_disagreement=True),mechanism_disabled_mutant=dict(status='SAT',literal_witness=dict(T=T,q=q,plaintext=[[1,1]])),pins=[pin(engine_source(engine)),pin(ROOT/'scripts/tc1154_models.py')]))
    clock('stage1_decoder_controls_checkpoint',packets=6,faults=2,mutants=1)

if __name__=='__main__':
    if sys.argv[1]=='count':recount()
    elif sys.argv[1]=='controls':
        if len(sys.argv)>2 and sys.argv[2]=='native':controls('tc1154_native','native2')
        elif len(sys.argv)>2 and sys.argv[2]=='pull':controls('tc1154_pull_sat.py','pull1')
        else:controls()
