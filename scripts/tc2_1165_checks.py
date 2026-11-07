"""Exact TC2 counts and independent complete reduced puzzle key sets."""
from tc2_1165_source import *
from tc2_1165_runner import child

def count():
    clock('stage1_count_before')
    defs('scripts/kc1152_k0count.py',['ball','allowed'],globals())
    census=[];perms=0
    for n in range(3,9):
        a=max(1,n//3);good=0;total=0
        for p in itertools.permutations(range(n)):
            perms+=1;d=defect(p);t=canonical_tape(p);assert len(t)==d and endpoint(t,n)==list(p)
            if d in (0,2):
                total+=1;good+=legal([list(range(n))]+[list(p)]*(a-1),n,a,2) if a>1 else int(p.index((banks(n,a)[0]-1)%n) not in banks(n,a))
        # The legal count is one unknown letter with t outside the bank.
        rs=banks(n,a);t=(rs[-1]-1)%n
        good=sum(1 for p in itertools.permutations(range(n)) if defect(p) in (0,2) and p.index(t) not in rs)
        assert total==ball(n,2) and good==allowed(n,a,2)
        census.append(dict(n=n,a=a,ball=total,legal=good))
    sites=[[None]*n for n in L];cells=0;forks=[];fork_nodes=[]
    def walk(node,start):
        nonlocal cells
        if isinstance(node,int):ids,end,children=[node],L[node],[]
        else:ids,end,children=node
        block=list(range(cells,cells+end-start));cells+=end-start
        for b in ids:sites[b][start:end]=block
        if children:forks.append(len(children))
        firsts=[walk(child,end) for child in children]
        if children:fork_nodes.append(firsts)
        return block[0]
    walk(TOPO,0);assert cells==918 and sorted(forks)==[2,2,3,3,3]
    lgp=math.log10(27/83)+917*math.log10(27/82)
    for k in forks:
        for j in range(1,k):lgp+=math.log10((27-j)/(82-j))-math.log10(27/82)
    per=allowed(83,27,2);M=per**26;N=M*math.factorial(83)
    prior=read(ROOT/'results/k0count_1152_20261106/COUNT_SUPPLEMENT1152.json')['reports'];old=next(x for x in prior if x['label']=='TC_m2_FIXEDFRAME_T0ID_FREE');assert old['N']==N
    rows=[]
    for label,length in [('R',0),('OPEN_L12',12),('OPEN_L24',24)]:
        known=set()
        for b,row in enumerate(sites):known.update(row[:min(length,OPEN[b])])
        counts=[len(known&set(group)) for group in fork_nodes];nonfork=len(known)-sum(counts)
        price=-nonfork*math.log10(27)-sum(sum(math.log10(27-j) for j in range(k)) for k in counts)
        value=math.log10(N)+lgp+price
        rows.append(dict(rung=label,unique_crib_trie_cells=len(known),body_crib_cells=sum(min(length,v) for v in OPEN),log10_crib_match=price,log10_iid_expected_classes=math.log10(N)+1027*math.log10(27/83)-sum(min(length,v) for v in OPEN)*math.log10(27),log10_iid_without_crib=math.log10(N)+1027*math.log10(27/83),log10_opening_conditioned_expected_classes=value,classification='IDENTIFIABLE_COUNTING_LABEL' if value<=-6 else 'LEGALITY_ONLY' if value>0 else 'BELOW_ONE_NOT_SIX_LOG_ADMITTED',graded_recovery=value<=0))
    write(R/'COUNTS1165.json',dict(status='PASS',radius=2,mechanical_bits=math.log2(M),naming_bits=math.log2(math.factorial(83)),allowed_endpoints_per_letter=per,trie_cells=cells,fork_sizes=forks,log10_fixed_key_conditioned_probability=lgp,rows=rows,reduced_census=census,permutations=perms,proof='Same1154conditional law: root27/83; each distinct non-root trie cell27/82, distinct sibling corrections(27-j)/(82-j). Specified crib letters cost1/27 per nonfork and1/(27)_k per known sibling group. All-finite-source named maps are singleton via0^t and a0^t probes. Linearity of expectation does not prove unique finite plaintext or solver power.',pins=[pin(ROOT/'scripts/tc1154_conditioning.py'),pin(ROOT/'scripts/kc1152_k0count.py')]))
    clock('stage1_count_checkpoint',rows=rows)

def sig(k):return tuple(map(tuple,k['T'])),tuple(k['q'])
def expected(ct,crib,n):
    out=set();tuples=0
    for p in itertools.permutations(range(n)):
        T=[list(range(n)),list(p)]
        if not legal(T,n,2,2):continue
        P=pulls(T,n)
        for q in itertools.permutations(range(n)):
            tuples+=1;pt=decode(ct,P,list(q),n,2)
            if pt is None or any(any(x!=y for x,y in zip(row,c)) for row,c in zip(pt,crib)):continue
            assert physical(pt,T,list(q),n,2)==ct;out.add((tuple(map(tuple,T)),tuple(q)))
    return out,tuples

def controls(engine):
    tagengine=os.environ.get('TC2_CONTROL_TAG',engine)
    clock('stage1_controls_before',engine=engine);rows=[];start=time.monotonic()
    for i,(n,mode) in enumerate([(4,'full'),(4,'none'),(5,'full'),(5,'two'),(6,'full'),(6,'full')]):
        key=uniform_key(1165000100+i,n,2,2);pt=[[0]*n,[1]+[0]*n,[0,1,1,0,1,0]*2];ct=physical(pt,key['T'],key['q'],n,2);crib=pt if mode=='full' else [r[:2] if mode=='two' else [] for r in pt]
        want,tuples=expected(ct,crib,n);attempts=[]
        for cap in (120,600):
            got,rec=child(engine,dict(n=n,a=2,radius=2,ciphertext=ct,crib=crib,enumerate_all=True,cap=cap,batch=4),f'{tagengine}_control{i}_{cap}')
            passed=got['status']=='SAT' and got.get('complete') and set(map(sig,got['keys']))==want
            for k in got['keys']:assert legal(k['T'],n,2,2) and physical(k['plaintext'],k['T'],k['q'],n,2)==ct
            attempts.append(dict(passed=passed,expected_keys=len(want),returned_keys=len(got['keys']),receipt=rec))
            if got['status']!='CAPPED':break
        rows.append(dict(case=i,n=n,mode=mode,tuples=tuples,passed=passed,attempts=attempts))
        if not passed:
            write(R/f'CONTROLS_{tagengine}_1165.json',dict(status='CAPPED' if got['status']=='CAPPED' else 'FAILED_CONTROL',rows=rows));return
    faults=[]
    for i,p in enumerate([dict(ciphertext=[[0],[1]],crib=[[0],[0]]),dict(ciphertext=[[0,0]],crib=[[1,1]]),dict(ciphertext=[[0,0]],crib=[[1,1]],disable_no_double=True)]):
        want='SAT' if i==2 else 'UNSAT';attempts=[]
        for cap in (120,600):
            got,rec=child(engine,dict(n=5,a=2,radius=2,cap=cap,**p),f'{tagengine}_fault{i}_{cap}');attempts.append(rec)
            if got['status']!='CAPPED':break
        assert got['status']==want,(engine,i,got)
        for k in got['keys']:assert legal(k['T'],5,2,2,disabled=i==2) and physical(k['plaintext'],k['T'],k['q'],5,2)==p['ciphertext']
        faults.append(dict(case=i,status=got['status'],expected=want,receipts=attempts))
    literal=dict(T=[list(range(5)),[2,0,1,3,4]],q=[2,1,0,3,4],plaintext=[[1,1]])
    assert physical(literal['plaintext'],literal['T'],literal['q'],5,2)==[[0,0]] and not legal(literal['T'],5,2,2) and legal(literal['T'],5,2,2,disabled=True)
    write(R/f'CONTROLS_{tagengine}_1165.json',dict(status='PASS',rows=rows,faults=faults,seconds=time.monotonic()-start,solver_seconds=sum(x['receipt']['seconds'] for r in rows for x in r['attempts'])+sum(x['seconds'] for r in faults for x in r['receipts']),peak_rss_bytes=max(max(x['receipt']['peak_rss_bytes'],x['receipt']['wait4_ru_maxrss_bytes']) for r in rows for x in r['attempts']),fault_premises=['At reset identical source letter must emit identical glyph.','Exact no-double rule forbids adjacent equal glyphs for every next source letter.'],literal_mutant_witness=literal))
    clock('stage1_controls_checkpoint',engine=engine,status='PASS')
if __name__=='__main__':
    if sys.argv[1]=='count':count()
    else:controls(sys.argv[1])
