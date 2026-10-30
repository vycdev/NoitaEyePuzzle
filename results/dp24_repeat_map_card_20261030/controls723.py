"""Immutable expected fixtures, actual faulty consumers, full serialized rehearsal."""
from common723 import *
import itertools,collections,copy,traceback
import reducers723 as P
import audit723 as A
import report723 as R
def h(i,j,a,b,n):return dict(i=i,j=j,start=a,end=a+n,other_start=b,other_end=b+n,length=n,offset=b-a)
def expected_fixtures():
    # Expected values are written before any consumer is invoked. The small
    # graph truth is set partitions, the card truth is literal histogram algebra.
    N=83;ns=[2,2,2,21,17,21,6,6,6]
    constant={f:None for f in H_ORDER};constant.update(flatness=234*82,b=83*82,bc=79*82,T_b=74*6805,T_bc=72*6805,EW_raw=1.,EW_b=1.,EW_bc=1.,C6=82*(83**2-sum(x*x for x in ns))/83)
    base=dict(passages=18,extras=13,closures=69,closure_status='EXACT',noncommuting=119,triangle_agreements=25,triangle_failures=0,max_offsets=0,doubles=0,S2=45,counts=[6,8,0,31,0],opportunities=[144,144,288,576,1152],R=363,J=111,M=252,E8=14/45)
    fixtures=dict(graph=[dict(S=[[7]*7,[7]*8,[7]*9],H=[h(0,1,2,3,3),h(1,2,4,2,2)],expected=dict(R=8,J=3,M=5,partition=[[2,10],[3,11,17],[4,12,18]])),dict(S=[[1,2,1],[1,2,1]],H=[],expected=dict(R=0,J=0,M=0,partition=[])),dict(S=[[1]*4],H=[h(0,0,0,1,3)],expected=dict(R=0,J=0,M=0,partition=[]))],constant_card=dict(S=[[0]*26 for _ in range(9)],H=[h(0,1,24,24,2)],expected=constant),selector_base=base,quantiles=[dict(values=[None,'INF',0,1],p=.5,expected=1),dict(values=list(range(40)),p=.025,expected=0),dict(values=list(range(41)),p=.025,expected=1),dict(values=list(range(40)),p=.975,expected=38),dict(values=[None],p=.5,expected=None),dict(values=['INF'],p=.025,expected='INF')],paired_truth=dict(states=[1024]*4,difference=0.,p_one_sided=None))
    save(D/'EXPECTED_FIXTURES.json',fixtures);return fixtures
def fixture_rows(allocation):
    out=[];base=load(D/'EXPECTED_FIXTURES.json')['selector_base']
    for a in allocation:
        for arm in ORDER:
            if arm.endswith('_NULL') and not a['null']:continue
            v=dict(base,**{k:a[k] for k in ('block','trial','source_trial','source_book_index','replica','language','stage','null')},id=arm)
            v.update({f:1. for f in H_ORDER});v.update(S2=45,E8=.2,R=363,J=111,M=252,doubles=0)
            # Four paired states independently repeated in every language/book/
            # prototype cell, so ties and allocation weights are visible.
            cellord=a['trial']//18
            state=(a['block']//8)%4
            v['C5']=state in ((2,3) if arm=='DP24' else (1,3) if arm=='K0' else (0,2) if arm=='DP24_NULL' else (0,1))
            v.update(J5=True,Q=True,E=v['C5'],E_late=v['C5'],FAIL=False)
            # Coherent legal inequalities for both C5 and its complement.
            if not v['C5']:v['counts']=[7,8,0,30,0]
            out.append(v)
    return out
def faulty_report(rows,allocation,target,fault):
    work=copy.deepcopy(rows)
    if fault=='direction':
        for r in work:
            if r['id'] in ('DP24','K0'):r['id']='K0' if r['id']=='DP24' else 'DP24'
    elif fault=='pair_join':
        for r in work:
            if r['id']=='K0':r['block']=(r['block']+8)%len(allocation)
    elif fault=='language':
        for r in work:r['language']='fi' if r['language']=='en' else 'en'
        # A real faulty stratum selector consulting the swapped role column.
        allocation=[dict(a,language='fi' if a['language']=='en' else 'en') for a in allocation]
    elif fault=='book':allocation=[dict(a,source_book_index=(a['source_book_index']+1)%9) for a in allocation]
    elif fault=='prototype':allocation=[dict(a,replica=(a['replica']+1)%4) for a in allocation]
    elif fault=='denominator':
        # Faulty writer silently drops failed/missing allocations.
        have={r['block'] for r in work if not r.get('FAIL')};allocation=[a for a in allocation if a['block'] in have]
    elif fault=='role':
        for r in work:
            if r['id']=='DP24_NULL':r['id']='K0_NULL'
    z=R.summarize(work,allocation,target)
    if fault=='mean_cells':
        # Real incorrect report aggregation: unweighted mean of book rates.
        z['scopes']['all']['DP24']['events']['E']['count']=sum(z['scopes'][f'book:{b}']['DP24']['events']['E']['count']/max(1,z['scopes'][f'book:{b}']['DP24']['allocated']) for b in range(9))/9*len(allocation)
    return z
def run():
    clock('controls_before');t=time.monotonic();g=G/'controls';g.mkdir(exist_ok=False);f=expected_fixtures();caught=[]
    for x in f['graph']:
        assert P.graph(x['S'],x['H'])==x['expected'];assert A.bfs(x['S'],x['H'])==x['expected']
    for fault in ('labels','openings','singletons','pairs','rank'):
        assert any(P.graph(x['S'],x['H'],fault)!=x['expected'] for x in f['graph']),fault;caught.append('join:'+fault)
    # All 1024 undirected five-node graphs, including duplicate/reversed edges.
    edges=list(itertools.combinations(range(5),2))
    for bits in range(1024):
        S=[[0] for _ in range(5)];H=[h(a,b,0,0,1) for k,(a,b) in enumerate(edges) if bits>>k&1]
        assert P.graph(S,H)==A.bfs(S,H)
    x=f['constant_card'];r=P.raw(x['S']);p=P.heldout(x['S'],x['H'],r);a=A.card(x['S'],x['H']);A.compare(p,x['expected'],H_ORDER);A.compare(a,x['expected'],H_ORDER)
    # Independent positive lag fixture: exact hit positions are1,5,8,16,32,64.
    aa=[0]+[2]*69;bb=[0]+[3]*69
    for lag in (1,5,8,16,32,64):bb[1+lag]=2
    r=P.raw([aa,bb]);a=A.lag([aa,bb]);A.compare(r,a,r.keys());assert r['S2']==5 and r['counts']==[1,2,1,1,1] and r['opportunities']==[4,4,8,16,32] and r['E8']==.6 and r['P8']==1
    p=P.heldout([aa,bb],[],r);assert p['F_early']==.2 and p['F_late']==.2 and p['rise']==2 and p['first_event_H']==0;A.compare(p,A.card([aa,bb],[]),H_ORDER)
    # Legal 25-distinct/30-long triangle, unequal bodies and overlapping windows.
    S=[list(range(25))+list(range(5))+[a] for a in (0,25,50)];S=[[x+25*i for x in s[:-1]]+[s[-1]] for i,s in enumerate(S)]
    H=[]
    for i,j in itertools.combinations(range(3),2):
        z=h(i,j,0,0,30);z.update(distinct=25,strength=5,literal_equalities=0,arrows=[[a,a+25*(j-i)] for a in range(25*i,25*i+25)]);H.append(z)
    expected=dict(passages=3,extras=3,closures=1,closure_status='EXACT',noncommuting=0,triangle_agreements=25,triangle_failures=0,max_offsets=1)
    assert P.floors(S,H)==expected;assert A.floor_scan(S,H)==expected
    base=f['selector_base'];truth=P.select(base);assert truth==dict(J5=True,C5=True,Q=True,E=True,E_late=False)
    for k,v in [('passages',17),('extras',12),('closures',68),('closure_status','UNKNOWN'),('noncommuting',118),('triangle_agreements',24),('triangle_failures',1),('doubles',1),('S2',44),('S2',96)]:
        z=dict(base);z[k]=v;assert not P.select(z)['C5'],(k,v)
    for counts,ops in [([7,8,0,30,0],[144,144,288,576,1152]),([6,7,0,32,0],[144,144,288,576,1152]),([0,8,0,37,0],[0,144,288,576,1152]),([6,0,0,39,0],[144,0,288,576,1152])]:assert not P.select(dict(base,counts=counts,opportunities=ops))['C5']
    for s2 in (45,95):assert P.select(dict(base,S2=s2))['C5']
    for fkey in ('R','J','M'):
        z=dict(base);z[fkey]-=1;assert not P.select(z)['Q']
    for e8,want in [(.227,True),(.2270001,False),(None,False)]:assert P.select(dict(base,E8=e8))['E_late']==want
    for fault,change in [('unknown',dict(closure_status='UNKNOWN')),('conflict',dict(triangle_failures=1)),('offset',{}),('q_or',dict(J=110))]:
        z=dict(base,**change);assert P.select(z,fault)!=P.select(z);caught.append('selector:'+fault)
    for x in f['quantiles']:assert R.quant(x['values'],x['p'])==x['expected']
    for a,b,expectedp in [(0,0,1),(7,0,1/128),(6,0,1/64),(1,1,.75)]:assert R.exact(a,b)==expectedp
    target=load(D/'PUBLISHED_H.json');allocation=load(D/'ALLOCATION.json');rs=fixture_rows(allocation)
    # Asymmetric immutable perturbations make real label/role/selector faults
    # observable, while the base4096 table exercises every paired state and ties.
    save(g/'base_rows.jsonl',{}) if False else None
    with (g/'base_rows.jsonl').open('w') as fd:
        for r in rs:fd.write(canonical(r))
    z=R.write(list(rows(g/'base_rows.jsonl')),allocation,target,g/'base_report')
    st=z['paired']['all']['DP24_vs_K0']['E']['states_00_01_10_11'];assert st==[1024]*4,st
    assert z['paired']['all']['DP24_vs_K0']['E']['p_one_sided']==R.exact(1024,1024)
    assert len((g/'base_report/TABLES.md').read_text().splitlines())==2+28*4+3+28*3*5
    # Whole table truth is reconstructed independently in reconstruct723.py.
    special=copy.deepcopy(rs)
    for r in special:
        if r['id']=='DP24':r['E']=r['C5']=r['block']<48 or r['language']=='en' and r['replica']==0 and r['source_book_index']==1
    baseline=R.summarize(special,allocation,target)
    for fault in ('direction','pair_join','language','book','prototype','role','mean_cells'):
        zz=faulty_report(special,allocation,target,fault);assert canonical(zz)!=canonical(baseline),fault;caught.append('report:'+fault)
    # Missing rows, capped nulls, zero corners, INF and no defined feature bands.
    miss=[dict(r,FAIL=True,reason='immutable cap fixture') if r['block']==0 else r for r in rs];miss=[r for r in miss if r['block']!=2]
    mz=R.summarize(miss,allocation,target);assert mz['scopes']['all']['DP24']['allocated']==4096 and mz['scopes']['all']['DP24']['completed']==4094
    assert canonical(faulty_report(miss,allocation,target,'denominator'))!=canonical(mz);caught.append('report:denominator')
    nulls=[dict(r,C5=False,E=False,E_late=False,**{f:None for f in H_ORDER}) for r in rs]
    nz=R.write(nulls,allocation,target,g/'empty_corner_report');assert nz['scopes']['all']['DP24']['depth']['p'] is None and nz['scopes']['all']['DP24']['H_placement']['b']['defined']==0
    infref=[dict(id='fixture',trial=i,**{f:('INF' if i%2 else None) for f in H_ORDER}) for i in range(4)];missing={f:None for f in H_ORDER};assert R.depth(missing,infref)['count']==16
    for ref in [infref,[dict(id='x',trial=i,**{f:i%3 for f in H_ORDER}) for i in range(41)]]:assert R.depth(target,ref)==R.fast_depth(target,ref)
    save(g/'control_rows_special.json',special);save(g/'control_rows_missing.json',miss);save(g/'control_rows_empty.json',nulls)
    save(g/'summary_special.json',baseline);save(g/'summary_missing.json',mz);save(g/'summary_empty.json',nz)
    clock('controls_core_checkpoint')
    save(D/'CONTROLS_CORE.json',dict(status='PASS',exhaustive_graphs=1024,hand_graphs=len(f['graph']),constant_card_expected=f['constant_card']['expected'],positive_lag=True,legal_triangle=True,full_serialized_blocks=4096,roles=len(rs),faults_caught=caught,seconds=time.monotonic()-t,immutable_expected=pin(D/'EXPECTED_FIXTURES.json')))
if __name__=='__main__':
    try:run()
    except Exception:
        d=G/'controls';d.mkdir(exist_ok=True);(d/'FAILED_ATTEMPT_1.txt').write_text(traceback.format_exc());raise
