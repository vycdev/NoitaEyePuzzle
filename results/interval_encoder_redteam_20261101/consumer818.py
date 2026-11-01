"""Independent semantic/report consumer and B reconstruction. No import of A.
Shared: literal domain, JSON byte convention, schema spelling. All arithmetic,
inverse, aggregate formulae, decision and report parsing are separately expressed.
"""
import json,hashlib,itertools
import integer_b818 as B
from domain818 import domain,NAMES

def bytes_of(x): return (json.dumps(x,ensure_ascii=True,separators=(',',':'),sort_keys=True)+'\n').encode()
def sha(x): return hashlib.sha256(bytes_of(x)).hexdigest()
def build_b():
    rows=[]
    for ident,alphabet,word,name in domain():
        item=B.encode(word,alphabet,name); item.update(id=ident); rows.append(item)
    iterator=[]
    for name in NAMES:
        counter=[0]
        def limited():
            for _ in range(5): counter[0]+=1; yield 0
            raise RuntimeError('FUTURE_SYMBOL_REQUESTED')
        gen=B.stream(limited(),2,name); first=next(gen); gen.close()
        iterator.append(dict(name=name,read=counter[0],first=first))
    words=[[],[],[0],[0]*5]; carried=[]; reset=[]; p=82; decoded=[]
    for source in words:
        item=B.encode(source,2,'identity',p)
        carried+=item['labels']; reset+=B.encode(source,2)['labels']
        recovered,used,p=B.decode_one(item['labels'],2,'identity',p)
        assert used==len(item['labels']); decoded.append(recovered)
    joined=[]; pos=0; p=82
    while pos<len(carried):
        source,used,p=B.decode_one(carried[pos:],2,'identity',p); joined.append(source); pos+=used
    ep=B.encode([],81); lm=B.encode([0],2)
    aux={'iterator':iterator,'words':words,'carry':carried,'reset':reset,'decoded':decoded,
         'joined':joined,'carry_no_doubles':not any(x==y for x,y in zip(carried,carried[1:])),
         'reset_boundary_equal':reset[0]==reset[1],
         'endpoint_equal':ep['L']==[81,82] and ep['U']==[1,1] and ep['digits']==[81] and ep['labels']==[81],
         'legal_mutation':{'labels':lm['labels'],'decoded':lm['decoded'],'canonical':lm['checks']==[]}}
    claims={'point_common_prefix':True,'future_code_maximality':False,'copied_block_transport':False,
            'flatness':False,'mod101':False,'recovery_credit':False}
    return {'schema':'interval818-v1','claims':claims,'rows':rows,'aux':aux}

def summary_b(cat,errors):
    rows=cat['rows']; groups=[]; collisions=[]; proper=[]
    for a in [2,3,27,30]:
        for name in NAMES:
            seq=list(filter(lambda r:r['a']==a and r['name']==name,rows))
            pairs=0
            for x,y in itertools.combinations(seq,2):
                pairs+=1; u=tuple(x['labels']); v=tuple(y['labels'])
                if u==v: collisions.append([x['id'],y['id'],name])
                elif tuple(itertools.islice(u,len(v)))==v or tuple(itertools.islice(v,len(u)))==u:
                    proper.append([x['id'],y['id'],name])
            groups.append(dict(a=a,name=name,rows=len(seq),pairs=pairs))
    return {'schema':'interval818-v1','rows':len(rows),'source_cases':len({r['id'] for r in rows}),
            'groups':groups,'pair_comparisons':sum(g['pairs'] for g in groups),
            'collisions':collisions,'proper_prefixes':proper,
            'labels':sum(map(lambda r:len(r['labels']),rows)),
            'pre':sum(map(lambda r:len(r['pre']),rows)),
            'eof':sum(map(lambda r:r['cost']['eof_labels'],rows)),
            'max_bits':max(map(lambda r:r['bits'],rows)),'errors':list(errors),
            'catalogue_sha256':sha(cat),'claims':cat['claims']}
def decision_b(s):
    admissible=s['rows']==2721 and s['source_cases']==907 and s['pair_comparisons']==589833
    admissible=admissible and s['errors']==[] and s['collisions']==[] and s['proper_prefixes']==[]
    admissible=admissible and s['claims']=={'point_common_prefix':True,'future_code_maximality':False,
        'copied_block_transport':False,'flatness':False,'mod101':False,'recovery_credit':False}
    return {'schema':'interval818-v1','verdict':['FAILED_CONTROL','REPLICATION_COMPLETE'][bool(admissible)],
            'summary_sha256':sha(s)}
def report_b(s,d): return b'Interval encoder audit818\n'+bytes_of(dict(summary=s,decision=d))
def finish_b(cat):
    # Independent construction of the complete expected objects, not a primary report adapter.
    s=summary_b(cat,[]); d=decision_b(s); report=report_b(s,d)
    return {'catalogue':cat,'summary':s,'decision':d,'report':report,
            'parsed':json.loads(report[len(b'Interval encoder audit818\n'):])}

def consume(bundle,truth):
    faults=[]; cat=bundle['catalogue']; s=bundle['summary']; d=bundle['decision']
    # Exact frozen domain, independently enumerated; not the report's declared count.
    expected=[(cid,name,a,w) for cid,a,w,name in domain()]
    actual=[(r.get('id'),r.get('name'),r.get('a'),r.get('source')) for r in cat['rows']]
    if actual!=expected: faults.append('frozen_domain')
    if cat!=truth:
        faults.append('complete_semantic_mismatch')
        if not s['errors']: faults.append('unreported_semantic_error')
    calculated=summary_b(cat,s['errors'])
    if calculated!=s: faults.append('summary_mismatch')
    if decision_b(calculated)!=d: faults.append('decision_mismatch')
    try:
        raw=bundle['report']; prefix=b'Interval encoder audit818\n'
        if not raw.startswith(prefix): raise ValueError('head')
        parsed=json.loads(raw[len(prefix):])
        if parsed!={'summary':s,'decision':d} or raw!=report_b(s,d): faults.append('report_mismatch')
        if bundle.get('parsed')!=parsed: faults.append('production_parser_mismatch')
    except (ValueError,TypeError,KeyError): faults.append('report_parse')
    if d['verdict']!='REPLICATION_COMPLETE': faults.append('negative_production_decision')
    return {'verdict':'FAILED_CONTROL' if faults else 'PASS','faults':faults}
