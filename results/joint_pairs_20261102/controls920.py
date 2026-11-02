"""Independent finite physical catalogues and real-path fault labels."""
from study920 import *
def actions(n,bank,K=1):
    X=sorted(bank)[:min(14,len(bank))];Y=[x for x in range(n) if x not in bank][:min(13,n-len(bank))]
    assert K==1
    return [[list(x),list(y)] for x in itertools.combinations(X,2) for y in itertools.combinations(Y,2)]
def fixture(n,a,seed):
    for retry in range(100):
        r=random.Random(seed+retry*10000);bank=next(gapbanks(n,a,[0]));act=actions(n,bank)
        key=dict(N=n,A=a,read=bank,D=r.sample(range(n),n),swaps=[r.choice(act) for _ in range(a)])
        pt=[[r.randrange(a) for _ in range(26)] for _ in range(2)];pt[1][:3]=pt[0][:3]
        pt[1][11:17]=pt[0][5:11]
        eq=[(0,t,1,t) for t in range(3)]+[(0,5+t,1,11+t) for t in range(6)]
        ct=encrypt(key,pt)
        if len(set(sum(ct,[])))==n:
            return dict(N=n,A=a,read=bank,D=key['D'],cipher=ct,eq=eq,solver_seed=seed),key,pt
    raise RuntimeError('tiny all-face draw cap')
def brute(p,rung,partial=None,known=None):
    n=p['N'];a=p['A'];count=0;visited=0
    readlist=banks(n,a) if rung=='J3' else [p['read']]
    for bank in readlist:
        aa=actions(n,bank);choices=[aa for _ in range(a)]
        for letter,row in (known or {}).items():choices[letter]=[row]
        decks=[p['D']] if rung=='J1' else itertools.permutations(range(n))
        for deck in decks:
            if partial and any(c>=0 and c!=deck[i] for i,c in enumerate(partial)):continue
            for act in itertools.product(*choices):
                k=dict(N=n,A=a,read=bank,D=list(deck),swaps=list(act));visited+=1
                pt=decode(k,p['cipher'])
                if pt is None:continue
                if all(pt[b][t]==pt[c][u] for b,t,c,u in p['eq']):count+=1
    return dict(count=count,visited=visited)
def label_result(operation,expected_status=None):
    try:
        z=operation()
        if expected_status is not None and z['status']!=expected_status:return 'FAILED_CONTROL'
        return 'PASS'
    except (AssertionError,ValueError,RuntimeError):return 'FAILED_CONTROL'
def controls():
    clock('stage2_before');t0=time.monotonic();rows=[]
    for j,(n,a,rung) in enumerate([(6,2,'J1'),(6,2,'J2'),(6,2,'J3'),(7,2,'J1'),(7,2,'J2'),(8,3,'J1'),(8,3,'J2')]):
        p,k,pt=fixture(n,a,920021200+j);known=None;partial=None
        if n==8 and rung=='J2':
            # Exact nontrivial component fibre: one action and two labels unknown.
            known={x:k['swaps'][x] for x in (1,2)};partial=k['D'][:];partial[0]=partial[1]=-1
        if n==7 and rung=='J2':partial=k['D'][:];partial[0]=partial[1]=-1
        for fault in (False,True):
            q=copy.deepcopy(p)
            if fault:q['cipher'][1][0]=(q['cipher'][1][0]+1)%n
            oracle=timed('catalogue_literal',lambda:brute(q,rung,partial,known))
            mm=maps(k);given={x:mm[x*n:(x+1)*n] for x in known} if known else None
            if rung=='J3':
                count=0;nodes=0
                for number in (0,1):
                    z=cube(q,rung,number,30,f'tiny_{j}_{int(fault)}_{number}',K=1,enum=True)
                    assert z['status']!='UNKNOWN';count+=z['solutions'];nodes+=z['nodes']
            else:
                z=core(q,q['read'],q['D'] if rung=='J1' else partial or [-1]*n,30,known=given,enum=True,K=1,tag=f'tiny_{j}_{int(fault)}')
                assert z['status']!='UNKNOWN';count=z['solutions'];nodes=z['nodes']
            assert count==oracle['count'],(n,a,rung,fault,count,oracle)
            rows.append(dict(N=n,A=a,rung=rung,corrupt=fault,count=count,literal_visited=oracle['visited'],nodes=nodes,passed=True))
            atomic(D/'CONTROLS_CHECKPOINT.json',dict(tiny=rows,passed_so_far=True));clock(f'control_catalogue_{j}_{int(fault)}')
            assert time.monotonic()-t0<850
    # Four full-size fresh membership plants, independently pinned under every
    # rung. This checks satisfiability, not unknown-key solver success.
    fresh=make_cohort('membership',[920021401,920021402,920021403,920021404],[0,2,1,3],False);members=[]
    for j,r in enumerate(fresh):
        p=read(r['input']);truth=read(r['truth']);key=truth['key'];m=maps(key);known={a:m[a*83:(a+1)*83] for a in range(27)}
        for rung in ('J1','J2','J3'):
            z=cube(p,rung,0,5,f'membership_{j}_{rung}',known=known,pinned_deck=key['D'],pinned_bank=key['read'])
            assert z['status']=='SAT' and z['witness']['result']['plaintext']==truth['plaintext']
            members.append(dict(case=j,rung=rung,status='SAT',characters=1027))
    # Faults travel through native input, emitted class audit, independent
    # physical witness validation, and the same final-label function.
    p=read(fresh[0]['input']);key=read(fresh[0]['truth'])['key'];m=maps(key);known={a:m[a*83:(a+1)*83] for a in range(27)};expected=p['eq']
    cs=partition(L,expected);group=next(c for c in set(cs) if cs.count(c)>1 and any(t>30 and cs[OFF[b]+t]==c for b,t in read(ROOT/'results/map_key_constraints_20261102/POSITIONS.json')['map_positions']))
    dropped=copy.deepcopy(p);dropped['eq']=[e for e in expected if cs[OFF[e[0]]+e[1]]!=group]
    shifted=copy.deepcopy(p);shifted['eq']=expected[:-1]+[(expected[-1][0],expected[-1][1],expected[-1][2],expected[-1][3]+1)]
    faults={}
    for label,q in [('dropped_equality_class',dropped),('shifted_passage',shifted)]:
        faults[label]=label_result(lambda q=q:core(q,q['read'],q['D'],5,known=known,tag='fault_'+label,expected=expected))
        assert faults[label]=='FAILED_CONTROL',faults
    src=(D/'joint920.cpp').read_text();mutant=G/'broken_rule.cpp'
    assert 'p=(p+N-1)%N;' in src
    mutant.write_text(src.replace('p=(p+N-1)%N;','p=(p+N-2)%N;'))
    timed('fault_compile',lambda:subprocess.run(['clang++','-O2','-std=c++17',str(mutant),'-o',str(G/'broken_rule')],check=True))
    faults['broken_propagation']=label_result(lambda:core(p,p['read'],p['D'],5,known=known,tag='fault_rule',binary=G/'broken_rule'),expected_status='SAT')
    assert faults['broken_propagation']=='FAILED_CONTROL'
    # Verify both independent bank enumerators have exactly the same set.
    bankchecks=[]
    for n,a in [(6,2),(7,2),(8,3)]:
        one={tuple(x) for x in banks(n,a)};two=list(gapbanks(n,a,range(n)))
        assert len(two)==len(set(map(tuple,two))) and one==set(map(tuple,two))
        bankchecks.append(dict(N=n,A=a,ordered_banks=len(one),passed=True))
    atomic(D/'CONTROLS.json',dict(passed=True,tiny=rows,full_size_membership=members,faults=faults,bank_catalogues=bankchecks,seconds=time.monotonic()-t0,independent_counters='literal physical inverse enumerate all legal keys vs native P DFS; scaled one-swap law',no_gate_credit=True))
    clock('stage2_complete')
if __name__=='__main__':controls()
