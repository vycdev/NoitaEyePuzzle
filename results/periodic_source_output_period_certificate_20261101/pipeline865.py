"""Serial routes, prospective static checks, fault controls and complete comparison."""
import ast, copy, hashlib, json, math, resource, time
from pathlib import Path
import common865 as S
import c865 as C

PLAN=dict(parses=3,unused=8,forecast=2,actual=6,
    preparation=['freeze','controls','forecast','delivery'],fixed_parts=['preparation','controls','delivery','tails'],
    binding='C.verify',result='semantic',finally_required=True,empty_C=True,cap0_C=True)

def boundary(raw):
    receipt={'parser_calls':0,'C_calls':0,'passes':[]}; semantic=None
    for pass_number in range(3):
        try:
            receipt['parser_calls']+=1
            parsed=S.strict(raw)
            receipt['C_calls']+=1
            semantic=C.verify(parsed)
            receipt['passes'].append(dict(parse=True,C=True,result=semantic))
        except Exception as exc:
            receipt['passes'].append(dict(error=type(exc).__name__,message=str(exc),C_started=receipt['C_calls']>pass_number))
        finally:
            receipt['finished_pass']=pass_number+1
    return receipt

def accepted(receipt): return all(p.get('C') is True for p in receipt['passes']) and len(receipt['passes'])==3

def static_check(source,plan):
    tree=ast.parse(source)
    funcs=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='boundary']
    assert len(funcs)==1
    fn=funcs[0]
    assert any(isinstance(n,ast.Import) and any(a.name=='c865' and a.asname=='C' for a in n.names) for n in tree.body)
    assert plan==PLAN
    loop=next(n for n in fn.body if isinstance(n,ast.For))
    assert ast.unparse(loop.iter)=='range(3)'
    c_calls=[n for n in ast.walk(fn) if isinstance(n,ast.Call) and ast.unparse(n.func)=='C.verify']
    assert len(c_calls)==1
    assert any(isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='semantic' for t in n.targets)
        and isinstance(n.value,ast.Call) and ast.unparse(n.value.func)=='C.verify' for n in ast.walk(fn))
    assert any(isinstance(n,ast.Try) and n.finalbody for n in ast.walk(fn))
    returns=[n for n in ast.walk(fn) if isinstance(n,ast.Return)]
    assert len(returns)==1 and returns[0] is fn.body[-1]
    assert not any(isinstance(n,ast.If) for n in fn.body)
    # This AST path also guarantees empty and cap0 have no early-return branch.
    S_events=69120*4+7968*83+8*5; V=77096
    coord=6*S_events+40000+300000+8*V+3*(2*S_events+9*V+350000)+1600000
    assert coord==16942728 and coord<S.UNIT['coordinates']
    phase=288*(2*4+2*8+6*12)+3984+4
    equality=288*(2+4+18)+48+2
    primes=288*(2+4+12)+40+2
    base_records=4*(5230+phase+equality+primes)+16272
    mutant_records=base_records+4*(2880*6+24*4+2*2)
    baseline_records=base_records+83000
    assert (phase,equality,primes,base_records)==(31636,6962,5226,212488)
    assert max(mutant_records,baseline_records)<S.UNIT['records']
    funded={k:S.FIXED[k]+16*S.UNIT[k] for k in S.CAPS}
    assert all(funded[k]<S.CAPS[k] for k in S.CAPS)
    return dict(domain_rows=5230,event_upper=V,event_sites=S_events,coordinate_derivation=coord,record_derivation=dict(base=base_records,mutant=mutant_records,baseline_with_comparison=baseline_records),
        whole_funding=funded,caps=S.CAPS,third_parse=True,empty_C=True,cap0_C=True)

def precheck():
    source=Path(__file__).read_text(); good=static_check(source,PLAN)
    mutations={
        'missing_third_parse':(source.replace('range(3):','range(2):',1),PLAN),
        'missing_C_binding':(source.replace('import c865 as C','import c865 as C_missing'),PLAN),
        'undefined_C_callable':(source.replace('semantic=C.verify(parsed)','semantic=C_missing.verify(parsed)'),PLAN),
        'undefined_C_return':(source.replace('semantic=C.verify(parsed)','unused_result=C.verify(parsed)'),PLAN),
        'missing_finally':(source.replace('finally:\n','else:\n',1),PLAN),
        'empty_bypass':(source.replace("receipt={'parser_calls'", "if not raw: return {}\n    receipt={'parser_calls'",1),PLAN),
        'cap0_bypass':(source.replace("receipt={'parser_calls'", "if b'cap0' in raw: return {}\n    receipt={'parser_calls'",1),PLAN)}
    for key,patch in [('missing_unused',dict(unused=0)),('missing_forecast',dict(forecast=0)),
        ('missing_delivery',dict(fixed_parts=['preparation','controls','tails'])),
        ('missing_repeated_prep',dict(preparation=['freeze']))]:
        plan=PLAN.copy(); plan.update(patch); mutations[key]=(source,plan)
    rejected=[]
    for name,(src,plan) in mutations.items():
        try: static_check(src,plan)
        except (AssertionError,SyntaxError,StopIteration): rejected.append(name)
        else: raise AssertionError('static mutant survived: '+name)
    return dict(result='PASS',bound=good,rejected_static_mutants=rejected,plan=PLAN)

def mutate(raw,name):
    report=copy.deepcopy(S.strict(raw)); row=next(r for r in report['rows'] if r['id'].endswith('/01'))
    if name=='period_alias': row['observer']['least']=row['orbit']['E']
    elif name=='wrong_product_order': row['orbit']['P']=[report['menus'][0]['key']['U'][1][report['menus'][0]['key']['U'][0][x]] for x in range(4)]
    elif name=='wrong_wrap_carry': row['orbit']['phase'][2]=[3,False,1,3,1]
    elif name=='ignored_observed_cycle': row['orbit']['L']=1
    elif name=='false_full_order_equality': row['orbit']['least']=len(row['source'])*row['orbit']['order']
    elif name=='omitted_row': report['rows'].pop()
    elif name=='duplicate_row': report['rows'].append(copy.deepcopy(report['rows'][0]))
    elif name=='all_empty_rows': report['rows']=[]
    elif name=='wrong_inverse': row['inverse']['letters'][0]=-1
    elif name=='wrong_reset': report['menus'][0]['key']['D']=[0,1,2,3]
    elif name=='wrong_naming': report['menus'][1]['key']['R'][0]=0
    elif name=='wrong_witness': row['orbit']['certificate']['prime_failures'][0][-1]=99
    elif name=='wrong_verdict': row['decision']['original_valid']=False
    elif name=='wrong_summary': report['summary']['events']+=1
    elif name=='wrong_completion': report['status']='INCOMPLETE'
    elif name=='wrong_tag': report['menus'][0]['tag']='REJECT_UNIVERSAL_DOUBLES'
    elif name=='omitted_epsilon': report['epsilon'].pop()
    elif name=='duplicate_menu': report['menus'].append(report['menus'][0])
    else: raise ValueError(name)
    return S.canon(report)

def controls():
    from a865 import compute
    routes=[]
    for name,domain,rule in [('baseline','alias','ORIGINAL'),('zero_unchanged','zero','M2'),
        ('source_phase_rotation','phase','ORIGINAL'),('whole_naming','alias','ORIGINAL'),
        ('epsilon','alias','ORIGINAL'),('empty_domain','empty','ORIGINAL'),('genuine_cap0','cap0','ORIGINAL')]:
        raw=S.canon(S.assemble(compute,domain,rule)); receipt=boundary(raw)
        assert accepted(receipt),(name,receipt)
        routes.append(dict(name=name,expected='ACCEPT',bytes=len(raw),receipt=receipt))
    raw=S.canon(S.assemble(compute,'alias'))
    faults=('period_alias','wrong_product_order','wrong_wrap_carry','ignored_observed_cycle','false_full_order_equality',
        'omitted_row','duplicate_row','all_empty_rows','wrong_inverse','wrong_reset','wrong_naming','wrong_witness',
        'wrong_verdict','wrong_summary','wrong_completion','wrong_tag','omitted_epsilon','duplicate_menu')
    for name in faults:
        broken=mutate(raw,name); receipt=boundary(broken)
        assert not accepted(receipt) and receipt['parser_calls']==3 and receipt['C_calls']==3,(name,receipt)
        assert all('error' in p for p in receipt['passes'])
        routes.append(dict(name=name,expected='SEMANTIC_REJECT',bytes=len(broken),receipt=receipt))
    bads=dict(malformed=b'{',trailing=raw+b' null',duplicate_key=b'{"domain":"empty","domain":"full"}',nonfinite=b'{"x":NaN}')
    for name,broken in bads.items():
        receipt=boundary(broken)
        assert not accepted(receipt) and receipt['C_calls']==0 and receipt['parser_calls']==3,(name,receipt)
        routes.append(dict(name=name,expected='SYNTAX_REJECT_NO_C_CREDIT',bytes=len(broken),receipt=receipt))
    source_controls=[]
    for w,A,expect in [([],2,'NO_INFINITE_SOURCE'),([0],2,'PRIMITIVE'),([0,0],2,'REJECT_NONPRIMITIVE'),
        ([0,1,0,1],2,'REJECT_NONPRIMITIVE'),([2],2,'REJECT_SOURCE')]:
        got=S.validate_source(w,A); assert got==expect
        # Route source rejection through an otherwise complete report and the same C boundary.
        rr=S.strict(raw)
        if expect.startswith('REJECT'):
            rr['rows'][0]['source']=w
            rec=boundary(S.canon(rr)); assert rec['C_calls']==3 and not accepted(rec)
        else: rec=boundary(raw); assert accepted(rec)
        source_controls.append(dict(source=w,tag=got,receipt=rec))
    return dict(result='PASS',routes=routes,source_controls=source_controls,route_count=len(routes)+len(source_controls))

def tree_visits(obj):
    total=1
    if isinstance(obj,dict):
        total+=len(obj)
        for value in obj.values(): total+=tree_visits(value)
    elif isinstance(obj,list):
        for value in obj: total+=tree_visits(value)
    return total

def catalogue(label,representation,rule):
    if representation=='A': from a865 import compute
    elif representation=='B': from b865 import compute
    else: raise ValueError(representation)
    if representation=='B':
        assert not any(k in __import__('sys').modules for k in ('a865',)), 'B imported A'
    began=time.process_time(); report=S.assemble(compute,'full',rule)
    raw=S.canon(report); assert len(raw)<=S.REPORT_CAP
    receipt=boundary(raw)
    assert accepted(receipt),receipt
    C_receipt=receipt['passes'][0]['result']
    prefix=S.GENERATED/label; prefix.mkdir(exist_ok=False)
    # Each representation is sealed before any comparison reads the other output.
    for stream,obj in S.projections(report,C_receipt).items():
        (prefix/(stream+'.json')).write_bytes(S.canon(obj))
    (prefix/'boundary.json').write_bytes(S.canon(receipt))
    scalar_nodes=tree_visits(report)
    occurrences=4*(len(report['menus'])+len(report['epsilon'])+len(report['rows'])+C_receipt['phases']+C_receipt['prime_witnesses']+sum(len(r['source'])+r['physical']['actual_period']['candidate_checks'] for r in report['rows']))
    assert occurrences<=S.UNIT['records']
    assert scalar_nodes<=1500000
    elapsed=time.process_time()-began; assert elapsed<80
    files=[]
    for p in sorted(prefix.iterdir()):
        b=p.read_bytes(); files.append(dict(path=str(p.relative_to(S.ROOT)),size=len(b),sha256=hashlib.sha256(b).hexdigest()))
    seals=dict(label=label,representation=representation,rule=rule,files=files,report_bytes=len(raw),
        summary=report['summary'],C=C_receipt,occurrences=occurrences,report_tree_visits=scalar_nodes,cpu=elapsed,
        charges=S.UNIT,all_original_equations_verified=True)
    (S.ROOT/(label+'_SEAL.json')).write_bytes(S.canon(seals))
    return seals

def compare_pair(left,right):
    rows=[]
    for name in S.STREAMS:
        aa=(S.GENERATED/left/(name+'.json')).read_bytes()
        bb=(S.GENERATED/right/(name+'.json')).read_bytes()
        assert aa==bb,(name,'byte difference')
        parsed_a=S.strict(aa); parsed_b=S.strict(bb)
        C.same(parsed_a,parsed_b,'comparison/'+name)
        rows.append(dict(stream=name,bytes=len(aa),sha256=hashlib.sha256(aa).hexdigest(),byte_equal=True,semantic_equal=True))
    # Required third report parse is in boundary; comparison is an additional full parse.
    return dict(result='PASS',left=left,right=right,streams=rows,total_bytes=sum(r['bytes'] for r in rows))

def effect_forecast():
    # No main output exists. Forecast is independent arithmetic on prospective
    # frozen charges plus complete cold pilot/effect receipts, never cost refunds.
    a=S.strict((S.ROOT/'pilotA_SEAL.json').read_bytes()); b=S.strict((S.ROOT/'pilotB_SEAL.json').read_bytes())
    m1=S.strict((S.ROOT/'M1_SEAL.json').read_bytes()); m2=S.strict((S.ROOT/'M2_SEAL.json').read_bytes())
    comparison=compare_pair('pilotA','pilotB')
    assert a['summary']==b['summary']
    assert a['summary']['physical']==2906 and a['summary']['original_failure_cases']==0
    assert a['summary']['inverse_failure_cases']==0 and a['summary']['double_cases']==0
    assert m1['summary']['original_failure_cases']==2906
    assert m1['summary']['original_failure_events']==m1['summary']['events']
    assert m2['summary']['original_failure_cases']>0
    assert a['summary']['nonaligned']>0 and a['summary']['unobserved_order']>=2
    for seal in (a,b,m1,m2): assert seal['cpu']<80 and seal['all_original_equations_verified']
    # M1/M2 rows remain in actual false-rule labels and pass ORIGINAL-law semantic C.
    effects=[]
    for label,seal in [('M1',m1),('M2',m2)]:
        report=S.strict((S.GENERATED/label/'report.json').read_bytes())
        for name in (0,1):
            group=[r for r in report['rows'] if f'-n{name}/' in r['id']]
            effects.append(dict(rule=label,name=name,rows=len(group),failures=sum(r['physical']['failures']>0 for r in group),
                period_statistic_preserved=sum(r['decision']['period_agrees'] for r in group),
                actual_period_preserved=sum(r['physical']['actual_period']['least']==r['orbit']['least'] for r in group),
                unchanged=sum(r['physical']['wire']==r['physical']['original'] for r in group)))
    spent=4; remaining=2
    total={k:spent*S.UNIT[k]+2*remaining*S.UNIT[k]+8*S.UNIT[k]+S.FIXED[k] for k in S.CAPS}
    assert all(total[k]<S.CAPS[k] for k in S.CAPS)
    measured=sum(s['cpu'] for s in (a,b,m1,m2))
    predicted_two_main=2*max(a['cpu'],b['cpu'])
    assert measured+2*predicted_two_main+8*80+600<2000
    return dict(result='PASS',comparison=comparison,effects=effects,pre_main_components=total,
        caps=S.CAPS,spent_catalogues=spent,twice_remaining=2*remaining,eight_unused=8,
        fixed_included=S.FIXED,measured_cold_cpu=measured,independent_two_main_cpu_forecast=predicted_two_main,
        no_refund=True,main_authorized=True)
