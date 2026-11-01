"""ONE production schema/path, including fault controls. No fixture report path."""
import json, hashlib
from collections import Counter
from pathlib import Path
from domain818 import domain, NAMES, analytic_budget

PATH=['source_iterator','exact_encoder','inverse_and_reencoding','full_domain_validate',
      'production_summarize','final_decision','production_render','production_parse','independent_consumer']
CLAIMS={'point_common_prefix':True,'future_code_maximality':False,'copied_block_transport':False,
        'flatness':False,'mod101':False,'recovery_credit':False}
def serial(obj): return (json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n').encode()
def digest(obj): return hashlib.sha256(serial(obj)).hexdigest()

class Fence:
    def __init__(self): self.read=0
    def __iter__(self): return self
    def __next__(self):
        if self.read==5: raise RuntimeError('FUTURE_SYMBOL_REQUESTED')
        self.read+=1; return 0

def auxiliary(engine):
    streams=[]
    for name in NAMES:
        f=Fence(); gen=engine.stream(f,2,name)
        value=next(gen); gen.close()
        streams.append({'name':name,'read':f.read,'first':value})
    words=[[],[],[0],[0]*5]; carry=[]; reset=[]; decoded=[]; p=82
    for w in words:
        r=engine.encode(w,2,'identity',p); carry.extend(r['labels'])
        got,used,p=engine.decode_one(r['labels'],2,'identity',p)
        assert used==len(r['labels']); decoded.append(got)
        reset.extend(engine.encode(w,2)['labels'])
    remaining=list(carry); p=82; joined=[]
    while remaining:
        w,used,p=engine.decode_one(remaining,2,'identity',p); joined.append(w); remaining=remaining[used:]
    # Exactly aligned endpoint companion, through the same engine and inverse.
    # a=81 is ONLY an ancillary control, not an added source case in the catalogue.
    endpoint=engine.encode([],81)
    # Legal changed ciphertext companion: accepted as a different source.
    legal=engine.encode([0],2)
    return {'iterator':streams,'words':words,'carry':carry,'reset':reset,'decoded':decoded,
            'joined':joined,'carry_no_doubles':all(x!=y for x,y in zip(carry,carry[1:])),
            'reset_boundary_equal':reset[0]==reset[1],
            'endpoint_equal':endpoint['L']==[81,82] and endpoint['U']==[1,1]
                and endpoint['digits']==[81] and endpoint['labels']==[81],
            'legal_mutation':{'labels':legal['labels'],'decoded':legal['decoded'],'canonical':not legal['checks']}}

def build(engine):
    rows=[]
    for cid,a,w,name in domain():
        row=engine.encode(w,a,name)
        row['id']=cid; rows.append(row)
    return {'schema':'interval818-v1','claims':dict(CLAIMS),'rows':rows,'aux':auxiliary(engine)}

def validate(cat,engine,reference=None):
    errors=[]; expected=domain(); rows=cat.get('rows',[])
    wanted=[(cid,name) for cid,a,w,name in expected]
    actual=[(r.get('id'),r.get('name')) for r in rows]
    if actual!=wanted: errors.append('frozen_domain_order_missing_duplicate_or_extra')
    source={(cid,name):(a,w) for cid,a,w,name in expected}
    ref={(r['id'],r['name']):r for r in reference['rows']} if reference else None
    for i,r in enumerate(rows):
        key=(r.get('id'),r.get('name')); tag=f'row:{i}'
        if key not in source: errors.append(tag+':unknown'); continue
        a,w=source[key]
        if r.get('a')!=a or r.get('source')!=w: errors.append(tag+':source_domain')
        if r.get('checks'): errors.append(tag+':self_checks')
        try:
            got,used,p=engine.decode_one(r['labels'],a,r['name'])
            if got!=w or used!=len(r['labels']): errors.append(tag+':inverse_or_terminal')
            if r['decoded']!=got or r['used']!=used: errors.append(tag+':inverse_record')
            if r['replay']!=r['labels']: errors.append(tag+':replay')
            if any(c==d for c,d in zip(r['labels'],[r['seed']]+r['labels'][:-1])):
                errors.append(tag+':double')
            if r['bits']>2048: errors.append(tag+':arithmetic_cap')
            if r.get('capped',False): errors.append(tag+':capped')
        except (ValueError,KeyError,ArithmeticError): errors.append(tag+':decode_reject')
        if ref and r!=ref.get(key): errors.append(tag+':complete_row_mismatch')
    if cat.get('claims')!=CLAIMS: errors.append('claim_scope')
    aux=cat.get('aux',{})
    if not aux.get('carry_no_doubles') or aux.get('joined')!=aux.get('words'): errors.append('concat_carry')
    try:
        wire=aux['carry']; pos=0; state=82; decoded=[]
        if any(x==y for x,y in zip(wire,wire[1:])): errors.append('actual_concat_double')
        while pos<len(wire):
            text,used,state=engine.decode_one(wire[pos:],2,'identity',state)
            pos+=used; decoded.append(text)
        if decoded!=aux['words']: errors.append('actual_concat_source')
    except (ValueError,KeyError): errors.append('actual_concat_incomplete')
    if not aux.get('reset_boundary_equal') or not aux.get('endpoint_equal'): errors.append('boundary_companion')
    if reference and aux!=reference['aux']: errors.append('aux_mismatch')
    return errors

def summarize(cat,errors):
    rows=cat['rows']; groups=[]; collisions=[]; prefixes=[]; tested=0
    for a in (2,3,27,30):
        for name in NAMES:
            g=[r for r in rows if r.get('a')==a and r.get('name')==name]
            count=0
            for i,x in enumerate(g):
                for y in g[i+1:]:
                    count+=1; u=x['labels']; v=y['labels']
                    if u==v: collisions.append([x['id'],y['id'],name])
                    elif u==v[:len(u)] or v==u[:len(v)]: prefixes.append([x['id'],y['id'],name])
            tested+=count; groups.append({'a':a,'name':name,'rows':len(g),'pairs':count})
    return {'schema':'interval818-v1','rows':len(rows),'source_cases':len(set(r['id'] for r in rows)),
            'groups':groups,'pair_comparisons':tested,'collisions':collisions,'proper_prefixes':prefixes,
            'labels':sum(len(r['labels']) for r in rows),'pre':sum(len(r['pre']) for r in rows),
            'eof':sum(r['cost']['eof_labels'] for r in rows),'max_bits':max(r['bits'] for r in rows),
            'errors':list(errors),'catalogue_sha256':digest(cat),'claims':cat['claims']}

def decide(summary):
    ok=(summary['rows']==2721 and summary['source_cases']==907 and summary['pair_comparisons']==589833
        and not summary['errors'] and not summary['collisions'] and not summary['proper_prefixes']
        and summary['claims']==CLAIMS)
    return {'schema':'interval818-v1','verdict':'REPLICATION_COMPLETE' if ok else 'FAILED_CONTROL',
            'summary_sha256':digest(summary)}
def render(summary,decision):
    return b'Interval encoder audit818\n'+serial({'summary':summary,'decision':decision})
def parse(report):
    head,payload=report.split(b'\n',1)
    if head!=b'Interval encoder audit818' or not payload.endswith(b'\n'): raise ValueError('report framing')
    obj=json.loads(payload)
    if report!=render(obj['summary'],obj['decision']): raise ValueError('noncanonical report')
    return obj
def finish(cat,engine,reference=None,errors_hook=None,summary_hook=None,decision_hook=None,report_hook=None):
    errors=validate(cat,engine,reference)
    if errors_hook: errors=errors_hook(errors)
    summary=summarize(cat,errors)
    if summary_hook: summary_hook(summary)
    decision=decide(summary)
    if decision_hook: decision_hook(decision)
    report=render(summary,decision)
    if report_hook: report=report_hook(report)
    try: parsed=parse(report)
    except (ValueError,KeyError,TypeError): parsed=None
    return {'catalogue':cat,'summary':summary,'decision':decision,'report':report,'parsed':parsed,'path':PATH}
def save(bundle,directory):
    p=Path(directory); p.mkdir(parents=True,exist_ok=False)
    for key,name in [('catalogue','CATALOGUE.json'),('summary','SUMMARY.json'),('decision','DECISION.json')]:
        (p/name).write_bytes(serial(bundle[key]))
    (p/'REPORT.md').write_bytes(bundle['report'])
    manifest={x.name:{'bytes':x.stat().st_size,'sha256':hashlib.sha256(x.read_bytes()).hexdigest()}
              for x in p.iterdir() if x.is_file()}
    (p/'SEAL.json').write_bytes(serial(manifest))
    return manifest
