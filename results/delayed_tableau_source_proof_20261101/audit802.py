print('ENTRY802 audit',flush=True)
import faulthandler
faulthandler.enable()
import ast,collections,datetime,functools,hashlib,itertools,json,math,os,random,resource,signal,sys,time
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace
D=Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
sys.path.insert(0,str(D))
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),UV_THREADPOOL_SIZE='1')
signal.setitimer(signal.ITIMER_PROF,max(.001,1100-time.process_time()))
import independent802 as ind
print('READY802 audit',flush=True)
START=datetime.datetime(2026,11,1,6,29,40,tzinfo=datetime.timezone.utc)

def save(name,v):
    target=D/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def clock(stage):
    now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds()
    with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=now.isoformat(),awake_upper_seconds=elapsed,self_cpu=time.process_time()))+'\n')
    assert elapsed<10800,'global awake limit'
    return elapsed

def extract(path,names,classname=None):
    src=Path(path).read_text();tree=ast.parse(src)
    body=tree.body if classname is None else next(x for x in tree.body if isinstance(x,ast.ClassDef) and x.name==classname).body
    nodes=[x for x in body if isinstance(x,(ast.FunctionDef,ast.ClassDef)) and x.name in names]
    assert len(nodes)==len(names),(path,names)
    text='\n\n'.join(ast.get_source_segment(src,x) for x in nodes)
    return text,[dict(name=x.name,line=x.lineno,end_line=x.end_lineno,path=str(Path(path).relative_to(ROOT))) for x in nodes]

LOCATORS=[]
def history():
    from pysat.solvers import Solver
    base=ROOT/'results/delayed_rung_reissue_20261101'
    def get(file,names,classname=None):
        code,loc=extract(base/file,names,classname);LOCATORS.extend(loc);return code
    ns={'NS':SimpleNamespace}
    exec(get('direct795.py',{'Expr','Var','Lit','Constraint','Model','expr','literal'}),ns)
    direct=SimpleNamespace(**ns)
    cn={'Solver':Solver,'itertools':itertools};code=get('sat_template795.py',{'CNF'});exec(code,cn)
    base_cnf=cn['CNF']
    # Exact two truth-preserving substitutions in the pinned historical compiler.
    old='if any(-x in row for x in row):return';new='seen=set(row)\n        if any(-x in seen for x in row):return'
    assert code.count(old)==1;code=code.replace(old,new)
    old='e=q.table;width=len(e.exprs);rows=[list(e.values)[i:i+width] for i in range(0,len(e.values),width)]'
    new='e=q.table;width=len(e.exprs);ev=list(e.values);rows=[ev[i:i+width] for i in range(0,len(ev),width)]'
    assert code.count(old)==1;code=code.replace(old,new);exec(code,cn)
    sn={};exec(get('encoder_template795.py',{'source'},'Encoding'),sn)
    bn={'itertools':itertools};exec(get('laws795.py',{'banks'}),bn)
    en={'direct':direct,'itertools':itertools,'flatten':lambda x:[v for r in x for v in r],'banks':functools.lru_cache(None)(bn['banks']),'source_support':sn['source']}
    exec(get('cnf_model795.py',{'Encoding'}),en)
    phys={'itertools':itertools};exec(get('laws795.py',{'encode','positions'}),phys)
    generator={'math':math};exec(get('source_model795.py',{'lcp','tree','params','source'}),generator)
    # Constants copied as AST literal assignments only; no other module code runs.
    src=ast.parse((base/'source_model795.py').read_text())
    for q in src.body:
        if isinstance(q,ast.Assign) and len(q.targets)==1 and isinstance(q.targets[0],ast.Name) and q.targets[0].id in ('LENGTHS','PREFIX','ORIGINAL_FORKS','C'):
            generator[q.targets[0].id]=eval(compile(ast.Expression(q.value),'<reviewed constants>','eval'),{'__builtins__':{},'list':list,'range':range})
    pn={'functools':functools,'itertools':itertools,'math':math,'F':Fraction,'openings':ind.openings,'old':SimpleNamespace(tree=ind.tree)}
    exec(get('source_probability.py',{'probability'}),pn)
    save('LOCATORS.json',LOCATORS)
    return SimpleNamespace(direct=direct,CNF=cn['CNF'],BaseCNF=base_cnf,Encoding=en['Encoding'],source=sn['source'],banks=en['banks'],encode=phys['encode'],positions=phys['positions'],generator=generator,probability=pn['probability'])

def pins():
    rows=json.loads((ROOT/'results/delayed_rung_reissue_20261101/RELOCATION.json').read_text());out=[]
    for row in rows:
        dest=ROOT/'results/delayed_rung_reissue_20261101'/row['destination'];assert sha(dest)==row['copy_sha256']
        original=ROOT/row['source']
        if original.exists():assert sha(original)==row['source_sha256']
        out.append(dict(path=str(dest.relative_to(ROOT)),sha256=sha(dest),bytes=dest.stat().st_size,original_present=original.exists()))
    # Delayed encoding class is byte-identical modulo import/path top-level code.
    ca,la=extract(ROOT/'results/delayed_open_rung_20261031/cnf_model785.py',{'Encoding'})
    cb,lb=extract(ROOT/'results/delayed_rung_reissue_20261101/cnf_model795.py',{'Encoding'})
    assert ca==cb
    seal={f:sha(D/f) for f in ('independent802.py','INDEPENDENT_SPEC.md')}
    assert seal=={'independent802.py':'7bc2e24871b21ce031723a7c5ea7d0be94c79b8bca9638c730ff510bcecb019e','INDEPENDENT_SPEC.md':'ec4c693110f86bd489aa7b43bb911d1dfc33ca9273f53d5fd05f9b354a2b258c'}
    save('PINS_VERIFIED.json',dict(rows=out,encoding_classes_identical=True,independent_seal=seal))

def ev_expr(e,row):return e.offset+sum(k*row[i] for i,k in e.terms.items())
def ir_valid(model,row):
    for v,x in zip(model.proto.variables,row):
        if not any(lo<=x<=hi for lo,hi in zip(v.domain[::2],v.domain[1::2])):return False
    def lit(i):return bool(row[i]) if i>=0 else not bool(row[-i-1])
    for q in model.proto.constraints:
        if not all(lit(i) for i in q.enforcement_literal):continue
        z=getattr(q,q.kind)
        if q.kind=='linear':
            v=sum(k*row[i] for i,k in zip(z.vars,z.coeffs));ok=any(lo<=v<=hi for lo,hi in zip(z.domain[::2],z.domain[1::2]))
        elif q.kind=='all_diff':
            vals=[ev_expr(e,row) for e in z.exprs];ok=len(vals)==len(set(vals))
        elif q.kind=='element':
            idx=ev_expr(z.linear_index,row);ok=0<=idx<len(z.exprs) and ev_expr(z.exprs[idx],row)==ev_expr(z.linear_target,row)
        elif q.kind=='table':
            width=len(z.exprs);vals=tuple(ev_expr(e,row) for e in z.exprs);tuples=[tuple(z.values[t:t+width]) for t in range(0,len(z.values),width)];ok=(vals not in tuples) if z.negated else (vals in tuples)
        elif q.kind in ('bool_and','bool_or','exactly_one'):
            ls=[lit(i) for i in z.literals];ok=all(ls) if q.kind=='bool_and' else (any(ls) if q.kind=='bool_or' else sum(ls)==1)
        else:raise ValueError(q.kind)
        if not ok:return False
    return True

def solve_model(H,M,bindings=()):
    C=H.CNF(M);C.sync()
    try:
        assumptions=[C.lit(v.index,x) for v,x in bindings];result=C.solver.solve(assumptions=assumptions)
        values=None
        if result:
            truth={v for v in C.solver.get_model() if v>0};values=[C.value(truth,v) for v in M.proto.variables]
            assert ir_valid(M,values),'CNF SAT violates independent IR interpretation'
        return dict(sat=result,variables=len(M.proto.variables),constraints=len(M.proto.constraints),sat_variables=C.next,clauses=C.clauses,values=values)
    finally:C.solver.delete()

def source_only(H,p,text):
    M=H.direct.Model();P=[[M.new_int_var(0,p['a']-1,f'p{i}_{t}') for t in range(L)] for i,L in enumerate(p['lengths'])]
    obj=SimpleNamespace(model=M,P=P,packet={'params':p});H.source(obj)
    return solve_model(H,M,[(v,x) for row,vals in zip(P,text) for v,x in zip(row,vals)])

def fixture(H,n=10,a=3,law='R',d=3,variant=0,source=True):
    p=ind.parameters(n,a);p.update(law=law,d=d,k=2)
    text=ind.instantiate(p,variant)
    key=ind.make_key(p,law,origin=(variant%a if law=='I' else 0));hk={**key,'B':key['bank'],'k':2,'d':d}
    assert ind.legal_key(key,p)
    ct,tr=ind.gather(key,text,d);assert ind.push(key,text,d)==ct
    assert H.encode(hk,text)==ct and H.positions(hk,text)==ct
    packet={'params':p,'ciphertext':ct}
    E=H.Encoding(packet,source=source,fixed_key=hk,fixed_text=text)
    r=solve_model(H,E.model)
    return dict(n=n,a=a,law=law,d=d,variant=variant,source_member=ind.source_member(p,text),tree=ind.tree(text),expected_tree=p['prefix'],constraint_result={k:v for k,v in r.items() if k!='values'},text=text,key=hk,ciphertext=ct)

LABELS=['FAILED_CONTROL','CONTROL_ORDER_MISSED','INPUT_LIMITED','INCOMPLETE','INSTRUMENT_WEAK','PILOT_TOO_SLOW','HISTORICAL_FAULT','ALGEBRAIC_EQUIVALENCE','PROOF_PARTIAL']
def finalize(state):
    if not state['controls']:return 'FAILED_CONTROL'
    if not state['order']:return 'CONTROL_ORDER_MISSED'
    if not state['inputs']:return 'INPUT_LIMITED'
    if not state['complete']:return 'INCOMPLETE'
    if not state['sensitive']:return 'INSTRUMENT_WEAK'
    if not state['timely']:return 'PILOT_TOO_SLOW'
    if state['fault']:return 'HISTORICAL_FAULT'
    if state['proved']:return 'ALGEBRAIC_EQUIVALENCE'
    return 'PROOF_PARTIAL'
def render(rows):
    return '|id|fixtures|variables|constraints|admitted|label|\n|---|---:|---:|---:|---:|---|\n'+''.join(f"|{r['id']}|{r['fixtures']}|{r['variables']}|{r['constraints']}|{r['admitted']}|{r['label']}|\n" for r in rows)
def parse(text):
    out=[]
    for line in text.splitlines()[2:]:
        v=line.strip('|').split('|');assert len(v)==6
        out.append(dict(id=v[0],fixtures=int(v[1]),variables=int(v[2]),constraints=int(v[3]),admitted=int(v[4]),label=v[5]))
    return out

def reporting(fx,target):
    base=dict(controls=True,order=True,inputs=True,complete=True,sensitive=True,timely=True,fault=False,proved=True)
    switches=[('controls',False),('order',False),('inputs',False),('complete',False),('sensitive',False),('timely',False),('fault',True),(None,None),('proved',False)]
    # Every row carries actual constructor/constraint counts, not invented status counts.
    rows=[]
    for i,(field,value) in enumerate(switches):
        state=base.copy()
        if field:state[field]=value
        rows.append(dict(id=str(i),fixtures=len(fx),variables=sum(x['constraint_result']['variables'] for x in fx),constraints=sum(x['constraint_result']['constraints'] for x in fx),admitted=sum(x['constraint_result']['sat'] for x in fx),label=finalize(state)))
    assert [r['label'] for r in rows]==LABELS
    save(target+'/rows.json',rows);save(target+'/fixtures.json',fx)
    txt=render(json.loads((D/target/'rows.json').read_text()));(D/target/'table.md').write_text(txt)
    parsed=parse(txt);assert parsed==rows
    # Separate validator reconstructs numerical fields directly from fixtures, without renderer/finalizer calls.
    from validator802 import validate_report
    validate_report(D/target)
    return rows

def setup():
    pins();H=history()
    save('INDEPENDENT_SEAL.json',dict(utc='2026-11-01T06:32:10Z',files={x:sha(D/x) for x in ('independent802.py','INDEPENDENT_SPEC.md')},order_pass=False,reason='methods_template795.py lines1-100 exposed compact_class before seal',delayed_and_source_methods_read_after_seal=True))
    for n in range(6,19):
        for a in range(3,n//2+1):assert ind.parameters(n,a)==H.generator['params'](n,a)
    save('SETUP.json',dict(status='PASS',safe_ast_only=True,source_parameters_identical_n=list(range(6,19)),runtime_boundary='one-hot SAT solver is trusted; no proof-certificate checker invoked',source_domain='original params N6..18,A3..floor(N/2),k2; nine bodies and all 36 exact prefixes',mechanical_domain='N>=4,2<=A<=floor(N/2),k2,d>=0,R/I,nonempty bodies; no renaming'))

def preflight():
    import components802 as comp
    H=history();pins()
    assert json.loads((D/'RUNTIME_CONTROLS.json').read_text())['status']=='PASS'
    fx=[fixture(H,11,3,'R',3,1),fixture(H,11,4,'I',0,1)]
    assert all(x['source_member'] and x['constraint_result']['sat'] for x in fx)
    source=comp.source_mutants(H,sys.modules[__name__],fx)
    for name in ('motif_zero','prefix_zero'):
        p=ind.parameters(11,3);p.update(law='R',d=3,k=2);key=fx[0]['key'];text=source['texts'][name]
        ct=H.encode(key,text);assert ct==ind.push({**key,'bank':key['B']},text,3)
        E=H.Encoding({'params':p,'ciphertext':ct},source=True,fixed_key=key,fixed_text=text);r=solve_model(H,E.model);assert not r['sat']
        fx.append(dict(n=11,a=3,law='R',d=3,id=name,text=text,key=key,ciphertext=ct,source_member=False,constraint_result={k:v for k,v in r.items() if k!='values'}))
    mechanics=comp.mechanical_mutants(H,sys.modules[__name__],fx)
    rows=reporting(fx,'generated/preflight-report')
    from validator802 import validate_observations
    observed=[dict(status=s,admitted=v) for s,v in (('SAT',True),('UNSAT',False),('CAP',None),('MISSING',None))]
    assert validate_observations(observed)
    bad=[dict(status='CAP',admitted=False)]
    try:validate_observations(bad)
    except AssertionError:cap_rejected=True
    else:cap_rejected=False
    assert cap_rejected
    from validator802 import validate_report
    import shutil
    corrupt=G/'preflight-corrupt';shutil.copytree(G/'preflight-report',corrupt,dirs_exist_ok=True)
    original=(corrupt/'table.md').read_text();wrong=original.replace('|16630|','|16631|');assert wrong!=original;(corrupt/'table.md').write_text(wrong)
    try:validate_report(corrupt)
    except AssertionError:lost_count_rejected=True
    else:lost_count_rejected=False
    assert lost_count_rejected
    # Full local primitive controls happen here before the timing pilot; they are not a full key/text census.
    tables,counts=comp.primitive_tables(H,ir_valid);assert sum(counts.values())==1220
    queues=comp.queue_tables();assert sum(len(c['rows']) for c in queues)==998
    qcnf=comp.queue_cnf_tables(H,queues);assert sum(c['external_assignments'] for c in qcnf)==19514
    banks=comp.bank_tables(H);assert sum(len(c['rows']) for c in banks)==5376
    motif=comp.motif_tables(H);assert sum(len(c['rows']) for c in motif)==300
    save('generated/preflight-science.json',dict(fixtures=fx,source=source,mechanics_mutants=mechanics,primitive_counts=counts,queue_cnf=qcnf,bank_counts=[{k:v for k,v in r.items() if k!='rows'} for r in banks]))
    save('PREFLIGHT.json',dict(status='PASS',runtime_controls=5,actual_fixtures=len(fx),actual_variables=sum(x['constraint_result']['variables'] for x in fx),actual_constraints=sum(x['constraint_result']['constraints'] for x in fx),actual_admitted=sum(x['constraint_result']['sat'] for x in fx),report_labels=len(rows),cap_as_unsat_rejected=cap_rejected,lost_count_rejected=lost_count_rejected,primitive_external_assignments=sum(counts.values()),motif_exemption_assignments=300,reachable_queue_transitions=998,queue_cnf_assignments=19514,bank_ordered_tuples=5376,required_late_controls=0,independence_order_failure_already_recorded=True))

def local_tables(H,target):
    import components802 as comp
    tables,counts=comp.primitive_tables(H,ir_valid);queues=comp.queue_tables();qcnf=comp.queue_cnf_tables(H,queues);banks=comp.bank_tables(H);motif=comp.motif_tables(H)
    assert sum(counts.values())==1220 and sum(len(c['rows']) for c in queues)==998 and sum(c['external_assignments'] for c in qcnf)==19514 and sum(len(c['rows']) for c in banks)==5376 and sum(len(c['rows']) for c in motif)==300
    data=dict(primitives=tables,primitive_counts=counts,queues=queues,queue_cnf=qcnf,banks=banks,motif=motif)
    save(target+'/tables.json',data)
    return data

def sensitivity(tables):
    faults=collections.Counter()
    for cell in tables['queues']:
        a,m,d=cell['a'],cell['m'],cell['d']
        for q,x,s,idx,nxt,old in cell['rows']:
            if d:
                faults['omit-current-plus-one']+=((s+x-(old+1 if old>=0 else 0))%m!=nxt)
                faults['forget-head-removal']+=((s+x+1)%m!=nxt)
                if old<0:faults['count-blank-as-zero-symbol']+=((s+x)%m!=nxt)
                if m!=a:faults['rail-modulus-A']+=(sum(v+1 for v in (q[1:]+(x,)) if v>=0)%a!=nxt)
                faults['read-after-enqueue']+=((x+nxt)%m!=idx)
            else:faults['d0-blank-action']+=(old!=-1)
            faults['ignore-current-shift']+=(x%m!=idx)
    for cell in tables['motif']:
        for body,idx,child,obs,token,wanted in cell['rows']:
            faults['remove-edited-exemption']+=((obs==token)!=bool(wanted))
            faults['exempt-at-seven']+=(((idx==7 and child==body) or obs==token)!=bool(wanted))
    assert len(faults)==9 and all(v>0 for v in faults.values())
    rows=[]
    for name,n in sorted(faults.items()):
        s=dict(controls=True,order=True,inputs=True,complete=True,sensitive=n>0,timely=True,fault=False,proved=True)
        lawful=finalize(s);s['sensitive']=False;missed=finalize(s)
        assert lawful=='ALGEBRAIC_EQUIVALENCE' and missed=='INSTRUMENT_WEAK'
        rows.append(dict(fault=name,distinguishing_assignments=n,lawful_instrument_label=lawful,missed_fault_label=missed))
    return rows

def freeze():
    assert json.loads((D/'PREFLIGHT.json').read_text())['status']=='PASS'
    files=['independent802.py','INDEPENDENT_SPEC.md','audit802.py','components802.py','rebuild802.py','validator802.py','runtime802.py','PROOF.md','boot754.py']
    save('FROZEN_DOMAIN.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={f:sha(D/f) for f in files},alphabet_sizes=[3,4],moduli='I=A; R=5 for local checks',delays=[0,1,3],primitive_assignments=1220,primitive_cnf_comparisons=2440,motif_assignments=300,queue_transitions=998,queue_cnf_assignments=19514,bank_tuples=5376,bank_admitted=148,source_fixtures=72,positive_source=24,source_zero=48,expected_cnf_sat=48,expected_cnf_unsat=24,fixture_product='N11 x A3,4 x R,I x d0,1,3 x variants0,1 positives; each cell also motif-zero and prefix-zero under source=True and False',literal_local_rows=7894,expected_faults=9,reserve_seconds=1800,factor_allowance=2,no_domain_shrink=True,preflight_outcomes_known=True,blindness_claim=False,independence_order_pass=False))

def verify_frozen():
    frozen=json.loads((D/'FROZEN_DOMAIN.json').read_text())
    for f,digest in frozen['files'].items():assert sha(D/f)==digest,('frozen changed',f)
    return frozen

def pilot():
    verify_frozen();t0=time.monotonic();ex=time.monotonic();H=history();ex=time.monotonic()-ex
    timings=[];digests=[];last=None
    for name in ('pilot-cold','pilot-warm'):
        t=time.monotonic();last=local_tables(H,'generated/'+name);timings.append(time.monotonic()-t);digests.append(sha(G/name/'tables.json'))
    assert digests[0]==digests[1]
    faults=sensitivity(last);save('SENSITIVITY.json',dict(status='PASS',local_faults=faults,mechanical_mutants=3,source_mutants=2,report_mutants=2,scope='finite instrument sensitivity; no family population power'))
    fixture_cost=[];fx=[]
    for a,law in ((3,'R'),(4,'I')):
        t=time.monotonic();r=fixture(H,11,a,law,3,0);assert r['source_member'] and r['constraint_result']['sat'];fixture_cost.append(time.monotonic()-t);fx.append(r)
    reporting(fx,'generated/pilot-report')
    remaining=10800-clock('pilot-budget-check')
    forecast=2*(3*max(timings)+2*72*max(fixture_cost)+3*ex)+1800
    passed=all(x['distinguishing_assignments']>0 for x in faults) and forecast<remaining
    save('PILOT.json',dict(status='PASS' if passed else 'PILOT_TOO_SLOW',extraction_seconds=ex,cold_tables_seconds=timings[0],warm_tables_seconds=timings[1],fixture_seconds=fixture_cost,table_hash=digests[0],factor2_forecast_with_delivery=forecast,remaining_seconds=remaining,delivery_reserve=1800,domain_unchanged=True,wall_seconds=time.monotonic()-t0,actual_cold_warm=True,whole_run_order_label='CONTROL_ORDER_MISSED'))
    assert passed,'binding timing/sensitivity stop'

def full(target='generated/full',independent_rebuild=False):
    import copy
    import rebuild802 as rebuilt
    verify_frozen();assert json.loads((D/'PILOT.json').read_text())['status']=='PASS'
    if (D/target).exists():raise RuntimeError('must start from empty own storage')
    H=history();tables=local_tables(H,target);allfx=[]
    for a,law,d in itertools.product((3,4),('R','I'),(0,1,3)):
        p=(rebuilt.parameters if independent_rebuild else ind.parameters)(11,a);p.update(law=law,d=d,k=2)
        assert p==ind.parameters(11,a)|dict(law=law,d=d,k=2)
        key=(rebuilt.fresh_key(p,law,1) if independent_rebuild else ind.make_key(p,law,origin=(1%a if law=='I' else 0)))
        hk={**key,'B':key['bank'],'k':2,'d':d};assert ind.legal_key(key,p)
        original=(rebuilt.fresh_text if independent_rebuild else ind.instantiate)(p,1)
        variants=[('positive0',(rebuilt.fresh_text if independent_rebuild else ind.instantiate)(p,0),True),('positive1',original,True)]
        for name in ('motif-zero','prefix-zero'):
            text=copy.deepcopy(original)
            if name=='motif-zero':
                for b,value in ((1,0),(2,1)):
                    for t in range(6,len(text[b])):text[b][t]=value
            else:text[8][0]=(text[8][0]+1)%a
            variants.extend([(name+'-source',text,True),(name+'-binding',text,False)])
        for name,text,use_source in variants:
            intended=name.startswith('positive');observed=(rebuilt.literal_support if independent_rebuild else ind.source_member)(p,text)
            assert observed==intended
            if independent_rebuild:ct=rebuilt.physical(key,text,d)
            else:ct=ind.gather(key,text,d)[0]
            assert ct==ind.push(key,text,d)==H.encode(hk,text)==H.positions(hk,text)
            E=H.Encoding({'params':p,'ciphertext':ct},source=use_source,fixed_key=hk,fixed_text=text);res=solve_model(H,E.model)
            assert res['sat']==(intended or not use_source)
            counts=dict(collections.Counter(q.kind for q in E.model.proto.constraints))
            assert set(counts)<=set(('linear','element','all_diff','table','exactly_one','bool_and','bool_or'))
            allfx.append(dict(id=f'{law}-A{a}-d{d}-{name}',n=11,a=a,law=law,d=d,text=text,key=hk,ciphertext=ct,source_member=observed,source_enabled=use_source,constraint_kinds=counts,constraint_result={k:v for k,v in res.items() if k!='values'}))
    assert len(allfx)==72 and sum(r['source_member'] for r in allfx)==24 and sum(r['constraint_result']['sat'] for r in allfx)==48
    reporting(allfx,target+'/report')
    summary=dict(fixtures=72,source_positive=24,source_zero=48,source_true_rejections=24,source_false_zero_admissions=24,admitted=48,rejected=24,characters=sum(sum(map(len,r['text'])) for r in allfx),variables=sum(r['constraint_result']['variables'] for r in allfx),constraints=sum(r['constraint_result']['constraints'] for r in allfx),primitive_rows=1220,motif_rows=300,queue_rows=998,queue_cnf_assignments=19514,bank_rows=5376,bank_admitted=148,all_physical_and_ir_replays=True)
    save(target+'/summary.json',summary)
    save('REBUILD.json' if independent_rebuild else 'FULL.json',summary)
    if independent_rebuild:
        comparisons={}
        for rel in ('tables.json','summary.json','report/rows.json','report/fixtures.json','report/table.md'):
            a0=G/'full'/rel;a1=D/target/rel;assert a0.read_bytes()==a1.read_bytes(),rel;comparisons[rel]=sha(a0)
        save('EMPTY_REBUILD.json',dict(status='PASS',files=comparisons,separate_source_checker=True,separate_parameter_text_key_construction=True,separate_physical_interpreter=True,all_expected_counts_asserted=True))

if __name__=='__main__':
    stage=sys.argv[1];clock('before-'+stage)
    if stage=='setup':setup()
    elif stage=='preflight':preflight()
    elif stage=='freeze':freeze()
    elif stage=='pilot':pilot()
    elif stage=='full':full()
    elif stage=='rebuild':full('generated/rebuild',True)
    else:raise ValueError(stage)
    clock('after-'+stage)
