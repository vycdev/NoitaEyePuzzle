"""Conditional held-back puzzle gate; never calls the actual Eye decoder."""
import cr1242_matched as matched
import cr1242_run as base
from cr1242_run import *

ROLE='held_back_gate'

def eligible(version,rung):
    assert version in (3,4) and rung in ('OT12','R')
    g=load(OUT/f'GRADE_m{version}_{rung}1242.json','complete same-information development power check')
    assert g['plants']==4 and g['nulls']==2 and g['powered']
    assert all(r['status'] in ('SAT','CAPPED','EXHAUSTED') for r in g['rows'])
    return g

def freeze(version,rung):
    eligible(version,rung);matched.configure(version)
    sources=load(OUT/'SOURCES1242.json')['sources']
    books=[r for lang in ('EN','FI') for r in sources if r['role']==ROLE and r['language']==lang]
    assert len(books)==4 and len({r['id'] for r in books})==4
    name=f'gate_m{version}_{rung}'
    files=[ROOT/'scripts/cr1242_gate.py',ROOT/'scripts/cr1242_matched.py',ROOT/'scripts/cr1242_run.py',
           GEN/'spec.json',GEN/('search_clock' if version==3 else 'search_r1'),GEN/('lm_mix3.json' if version==3 else 'lm_mix4.json')]
    dump(f'GATE_FREEZE_{name}1242.json',dict(utc=utc(),name=name,version=version,rung=rung,
         cap_seconds=600,workers=2,plants=4,nulls=4,books=[r['id'] for r in books],
         seeds=[1242000900000+version*10000+i*1000 for i in range(4)],
         source='One distinct held-back book per positive, unchanged paragraph-interior edited source law and independent naming stream. Four protected nulls, one per positive. No gate-book objective training.',
         information='Same fixed bilingual objective and source contract as powered development rung; OT12 first12true inner cells in every body, Rnone.',
         success='At least3of4owner successes at98%with legal full-key re-encryption and equivalence certificates; all4nulls completed and unreadable. Strict and exact reported separately.',
         seal='All8outputs sealed before any answer reveal. Incomplete gate never authorizes actual access.',
         files=[dict(path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(read(p,'conditional gate freeze')).hexdigest()) for p in files]))

def make(version,rung):
    eligible(version,rung);matched.configure(version);name=f'gate_m{version}_{rung}'
    f=load(OUT/f'GATE_FREEZE_{name}1242.json','prospective gate freeze before any held-back plant')
    for row in f['files']:assert hashlib.sha256(read(row['path'],'frozen gate dependency verification')).hexdigest()==row['sha256']
    source=load(OUT/'SOURCES1242.json');byid={r['id']:r for r in source['sources']};truths=[]
    original=base.load
    try:
        for bid,seed in zip(f['books'],f['seeds']):
            book=byid[bid]
            def restricted(path,purpose='gate source metadata',selected=bid):
                value=original(path,purpose)
                if Path(path)==OUT/'SOURCES1242.json':
                    value={**value,'sources':[r for r in value['sources'] if r['role']!=ROLE or r['id']==selected]}
                return value
            base.load=restricted
            truths.append(base.plant(seed,book['language'],role=ROLE))
    finally:base.load=original
    s=spec();truths += [matched.shuffle_null(t,seed+90000,s) for t,seed in zip(truths,f['seeds'])]
    rows=[];prefix=12 if rung=='OT12' else 0
    for i,truth in enumerate(truths):
        label=f'{name}_{i}';inp=GEN/'inputs'/f'{label}.txt';answer=GEN/'evaluator'/f'{label}.json'
        assert not inp.exists() and not answer.exists()
        answer.write_text(json.dumps(truth))
        givens={(b,t):z for b,row in enumerate(truth['plain']) for t,z in enumerate(row[:prefix])}
        nc=base.serialize(inp,truth['ct'],s,givens,600,mode=0)
        rows.append(dict(label=label,input=str(inp.relative_to(ROOT)),answer=str(answer.relative_to(ROOT)),
                         null=i>=4,language=truth['language'],rung=prefix,supplied_classes=nc,cap=600,
                         input_sha256=hashlib.sha256(inp.read_bytes()).hexdigest(),answer_sha256=hashlib.sha256(answer.read_bytes()).hexdigest()))
    (GEN/f'cohort_{name}.json').write_text(json.dumps(rows))
    dump(f'INPUTS_{name}1242.json',dict(utc=utc(),rows=[{k:v for k,v in r.items() if k!='answer'} for r in rows]))

def gate_grade(version,rung):
    matched.configure(version);name=f'gate_m{version}_{rung}';g=base.grade(name)
    assert g['plants']==4 and g['nulls']==4 and len(g['rows'])==8
    for row in g['rows']:
        if row['null']:
            row.update(owner=False,strict=False,exact=False,paired_reference_only=True)
            for k in ('differences','correct','inner_correct'):row.pop(k,None)
    g['gate_pass']=g['owner']>=3 and g['readable_nulls']==0
    g['gate_credit']='Conditional on independent equivalence replay and direct reading of any SAT null. Only the same frozen information/objective may be used on actual input.'
    dump(f'GRADE_{name}1242.json',g)

if __name__=='__main__':
    command,version,rung=sys.argv[1],int(sys.argv[2]),sys.argv[3]
    checkpoint('conditional_gate_'+command,version=version,rung=rung)
    if command=='freeze':freeze(version,rung)
    elif command=='make':make(version,rung)
    elif command=='grade':gate_grade(version,rung)
    else:
        eligible(version,rung);matched.configure(version);name=f'gate_m{version}_{rung}'
        base.runbatch(name,load(GEN/f'cohort_{name}.json'))
