"""Prospective fault recipes. Every case uses the complete production finish/consumer."""
import copy,json
from pathlib import Path
import rational_a818 as A
import pipeline818 as P
import consumer818 as C

# Expected changes are isolated; companions earn no fault sensitivity credit.
RECIPES=[
 ('endpoint_inclusion','row','interval endpoint displaced','FAILED_CONTROL'),
 ('leading_zero_loss','row','leading-zero digit removed','FAILED_CONTROL'),
 ('wrong_exclusion_inverse','row','inverse rank off by one','FAILED_CONTROL'),
 ('omitted_eof','row','canonicalize un-terminated interval','FAILED_CONTROL'),
 ('omitted_terminal_digit','row','last output removed','FAILED_CONTROL'),
 ('premature_stop','row','all output removed','FAILED_CONTROL'),
 ('false_future_maximality','claim','withdrawn claim asserted','FAILED_CONTROL'),
 ('source_corruption','source','other legal source encoded under wrong domain identity','FAILED_CONTROL'),
 ('reset_corruption','row','wrong initial previous register','FAILED_CONTROL'),
 ('order_corruption','row','wire renamed without rule/seed','FAILED_CONTROL'),
 ('concat_reset','aux','reset used where carried state required','FAILED_CONTROL'),
 ('missing_row','domain','one frozen identity absent','FAILED_CONTROL'),
 ('duplicate_row','domain','one identity duplicated','FAILED_CONTROL'),
 ('capped_row','row','capped row presented','FAILED_CONTROL'),
 ('suppressed_mismatch','errors','scientific error dropped before summarizer','FAILED_CONTROL'),
 ('summary_count','summary','summary count altered','FAILED_CONTROL'),
 ('decision','decision','decision changed after summarizer','FAILED_CONTROL'),
 ('report','report','rendered semantic count altered','FAILED_CONTROL'),
 ('canonical_padding','row','extra allowed digit after canonical EOF','FAILED_CONTROL'),
 ('boundary_termination','aux','boundary double and missing EOF planted','FAILED_CONTROL'),
 ('renaming_no_change','companion','whole-rule covariance','PASS'),
 ('endpoint_equality_no_change','companion','exact aligned endpoints legal','PASS'),
 ('reset_equality_no_change','companion','reset-body equality legal','PASS'),
 ('legal_source_mutation_no_change','companion','new valid code decodes its own source','PASS'),
]

def targeted(cat,key='a2_n5_00000',name='identity'):
    return next(r for r in cat['rows'] if r['id']==key and r['name']==name)
def row_from_source(r,word,p=82):
    item=A.encode(word,r['a'],r['name'],p); item['id']=r['id']; r.clear(); r.update(item)
def mutate(cat,name):
    r=targeted(cat); hooks={}
    # Every row mutation begins with a fresh exact encode and its inverse/replay,
    # then enters production full-domain validation, summary, decision and report.
    row_from_source(r,r['source'])
    if name=='endpoint_inclusion': r['U']=r['L'][:]
    elif name=='leading_zero_loss':
        assert r['digits'][0]==0
        r['digits']=r['digits'][1:]; r['labels']=r['labels'][1:]
    elif name=='wrong_exclusion_inverse': r['decoded']=[1]+r['decoded'][1:]
    elif name=='omitted_eof':
        L=A.F(*r['trace'][-1]['L']); U=A.F(*r['trace'][-1]['U'])
        ds,k,N=A.canonical(L,U); r['digits']=ds; r['labels']=A.labels(ds,r['name'])[0]
    elif name=='omitted_terminal_digit': r['labels']=r['labels'][:-1]
    elif name=='premature_stop': r['labels']=[]
    elif name=='false_future_maximality': cat['claims']['future_code_maximality']=True
    elif name=='source_corruption': row_from_source(r,[1])
    elif name=='reset_corruption': row_from_source(r,r['source'],0)
    elif name=='order_corruption': r['labels']=[82-x for x in r['labels']]
    elif name=='concat_reset': cat['aux']['carry']=cat['aux']['reset'][:]; cat['aux']['carry_no_doubles']=False
    elif name=='missing_row': cat['rows'].pop()
    elif name=='duplicate_row': cat['rows'].append(copy.deepcopy(cat['rows'][-1]))
    elif name=='capped_row': r['capped']=True
    elif name=='suppressed_mismatch':
        r['decoded']=[1]; hooks['errors_hook']=lambda errors:[]
    elif name=='summary_count': hooks['summary_hook']=lambda s:s.update(rows=s['rows']-1)
    elif name=='decision': hooks['decision_hook']=lambda d:d.update(verdict='FAILED_CONTROL')
    elif name=='report':
        def change(raw):
            obj=json.loads(raw.split(b'\n',1)[1]); obj['summary']['rows']-=1
            return b'Interval encoder audit818\n'+P.serial(obj)
        hooks['report_hook']=change
    elif name=='canonical_padding':
        ds=r['digits']+[0]; r['labels']=A.labels(ds,r['name'])[0]; r['digits']=ds
    elif name=='boundary_termination':
        cat['aux']['carry']=cat['aux']['reset'][:-1]; cat['aux']['carry_no_doubles']=False
    elif name=='renaming_no_change':
        cov=targeted(cat,name='affine17'); identity=targeted(cat)
        replacement=A.encode(cov['source'],cov['a'],'affine17'); replacement['id']=cov['id']
        assert replacement['labels']==[(17*c+9)%83 for c in identity['labels']]
        assert replacement['seed']==(17*identity['seed']+9)%83
        cov.clear(); cov.update(replacement)
    elif name.endswith('_no_change'): pass
    else: raise ValueError(name)
    return hooks

def run_one(base,truth,name,expected):
    cat=copy.deepcopy(base); hooks=mutate(cat,name)
    bundle=P.finish(cat,A,base,**hooks)
    result=C.consume(bundle,truth)
    assert result['verdict']==expected,(name,result)
    return {'name':name,'expected':expected,'consumer':result,'path':P.PATH,
            'production_verdict':bundle['decision']['verdict'],
            'validation_errors':len(bundle['summary']['errors']),
            'summary_sha256':P.digest(bundle['summary']),'report_sha256':P.hashlib.sha256(bundle['report']).hexdigest()}

def controls(out):
    p=Path(out); p.mkdir(parents=True,exist_ok=False)
    base=P.build(A); truth=C.build_b()
    initial=P.finish(base,A); observed=C.consume(initial,truth)
    assert observed['verdict']=='PASS',observed
    P.save(initial,p/'baseline_a'); P.save(C.finish_b(truth),p/'baseline_b')
    table=[]
    for name,stage,change,expected in RECIPES:
        result=run_one(base,truth,name,expected); result.update(stage=stage,expected_change=change); table.append(result)
    (p/'CONTROLS.json').write_bytes(P.serial({'baseline':observed,'recipes':table,'analytic_budget':P.analytic_budget()}))
    return {'faults_detected':sum(x['expected']=='FAILED_CONTROL' for x in table),
            'companions':sum(x['expected']=='PASS' for x in table),'rows':len(base['rows'])}

def pilot(control_dir,out):
    # Cold new process, unchanged production path and complete frozen domain.
    p=Path(control_dir); base=json.loads((p/'baseline_a/CATALOGUE.json').read_bytes())
    truth=json.loads((p/'baseline_b/CATALOGUE.json').read_bytes())
    observations=[]
    for name in ('boundary_termination','suppressed_mismatch','report'):
        observations.append(run_one(base,truth,name,'FAILED_CONTROL'))
    baseline=P.finish(base,A); verdict=C.consume(baseline,truth)
    assert verdict['verdict']=='PASS'
    result={'full_domain_rows':len(base['rows']),'baseline':verdict,'planted_faults':observations}
    Path(out).write_bytes(P.serial(result)); return result
