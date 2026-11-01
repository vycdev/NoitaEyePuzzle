"""Frozen pilot/main/independent-empty stages. Serial; no child processes."""
from copy import deepcopy
from common804 import *
from fixtures804 import scaling
from verifier804 import build,offsets
from reference804 import oracle,masked_bounds
from chain804 import run_case,consume
from bounds804 import build_bounds,consume_bounds

def constraints(case):
    opening=[];bad=[]
    for i,a in enumerate(case['bodies']):
        for j in range(i+1,len(case['bodies'])):
            b=case['bodies'][j];n=min(len(a),len(b));fork=0
            while fork<n and a[fork]==b[fork]:fork+=1
            opening.append(fork)
            if fork==n:continue
            start=None
            for t in range(fork+1,n+1):
                eq=t<n and a[t]==b[t]
                if eq and start is None:start=t
                if not eq and start is not None:
                    if t-start>=24:bad.append([i,j,start,t])
                    start=None
    return dict(opening_tree=opening,no24_bad=bad)

def independent_constraints(case):
    opening=[];violating=set()
    for i,a in enumerate(case['bodies']):
        for j,b in enumerate(case['bodies'][i+1:],i+1):
            first=next((t for t,pair in enumerate(zip(a,b)) if pair[0]!=pair[1]),min(len(a),len(b)))
            opening.append(first)
            for t in range(first+1,min(len(a),len(b))-23):
                if a[t:t+24]==b[t:t+24]:violating.add((i,j))
    return opening,sorted(violating)

def historical_check(old,cert):
    case=old['case'];off=offsets(case['bodies'])
    runs=sorted([i,j,a,a+d,b-a] for i,j,d,a,b in cert['runs'])
    assert runs==old['runs'],'801 maximal runs'
    for k in 'FCBOU':
        edges=sorted((off[i]+p,off[j]+q) for ((i,p),(j,q)) in old['category_edges'][k])
        assert edges==[(u,v) for u,v,label in cert['edges'] if label==k],('801 edge category',k)
    assert cert['metrics']=={k:old['row'][k] for k in ('R','J','M','largest')}
    assert cert['forced_metrics']==old['forced_metrics']
    convert=lambda parts:sorted(sorted(off[i]+p for i,p in part) for part in parts)
    assert [p for p in cert['parts'] if len(p)>1]==convert(old['literal_parts'])
    assert [p for p in cert['blocks'] if len(p)>1]==convert(old['forced_parts'])
    promotions=sorted([i,j,d,a,b,al,be,rb-ra] for i,j,d,a,b,al,be,ra,rb in cert['context'] if b-a<cert['L']+cert['s'])
    assert promotions==old['promotions']
    actual=constraints(case);indop,indbad=independent_constraints(case)
    assert actual['opening_tree']==old['opening_tree']==indop
    assert actual['no24_bad']==old['no24_bad']
    assert sorted(set((i,j) for i,j,a,b in actual['no24_bad']))==indbad
    assert list(map(len,case['bodies']))==[98,102,117,101,136,123,118,119,113]
    name=old['id']
    assert bool(actual['no24_bad'])==(name=='PERIODIC_BOUNDARY')
    assert (old['status']=='APPEND_ONLY_PRIMITIVE_BOUNDARY')==(name=='OVERWRITE_CONTEXT')
    assert (old['status']=='UNKNOWN_PROVENANCE')==(name=='UNKNOWN_RESIDUAL')
    assert cert['metadata_complete']==(name!='UNKNOWN_RESIDUAL')
    return dict(status=old['status'],no24_violations=len(actual['no24_bad']),
                opening_tree_sha256=sha(actual['opening_tree']),old_literal_largest=max(1,cert['metrics']['largest']))

def core(cert):
    return {k:v for k,v in cert.items() if k!='operations'}

def measured_case(case,L,s,identity,out,old=None):
    t0=cpu_used();cert=build(case,L,s,identity);t1=cpu_used()
    # Real chain performs a second complete verification and an independent
    # exhaustive observer, plus all serialization/rendering/parsing.
    path=out/(identity+'.certificate.json');inp=out/(identity+'.input.json')
    save(inp,case);save(path,cert);res=consume(inp,digest(inp),path);t2=cpu_used()
    n=list(map(len,case['bodies']))
    expectedQ=sum(n[i]*n[j]-min(n[i],n[j]) for i in range(len(n)) for j in range(i+1,len(n)))
    assert cert['operations']['character_comparisons']==expectedQ
    historical=historical_check(old,cert) if old else None
    if old is None:
        k=int(identity.split('_')[1]);assert cert['metrics']['largest']>=2*k
        assert cert['forced_metrics']['largest']==2
        assert constraints(case)['no24_bad']==[]
    row=dict(id=identity,label=cert['label'],**cert['metrics'])
    return dict(row=row,operations=cert['operations'],reference_operations=res['reference_operations'],
        build_cpu=t1-t0,chain_cpu=t2-t1,total_cpu=t2-t0,core_sha256=sha(core(cert)),
        input_sha256=sha(case),historical=historical)

def frozen():
    freeze=read(D/'DOMAIN_FREEZE.json')
    for pin in freeze['code_pins']:
        assert digest(pin['path'])==pin,'frozen implementation changed'
    for pin in freeze['native_pins']:
        assert digest(pin['path'])==pin,'frozen native input changed'
    for item in freeze['scaling']:
        assert digest(item['input_pin']['path'])==item['input_pin'],'frozen scaling input changed'
    return freeze

def scaling_input(freeze,k,s):
    item=next(x for x in freeze['scaling'] if x['k']==k and x['s']==s)
    case=read(item['input_pin']['path'])
    assert sha(case)==item['case_sha256']==sha(scaling(k,s))
    return case

def pilot():
    checkpoint('stage3_pilot_before');freeze=frozen();ledger,begin=science_budget()
    out=G/'pilot';out.mkdir(exist_ok=False)
    records=[];native=dict((old['id']+'_s'+str(old['s']),old) for pin,old in locate_native())
    for k in (1,2):
        for s in (0,3):records.append(measured_case(scaling_input(freeze,k,s),24,s,f'k_{k}_s{s}',out))
    for name in ('CONTEXT_SHORT','CONTEXT_BREAK','SHARED_TWO','COORDINATE_BREAK'):
        for s in (0,3):
            identity=name+'_s'+str(s);old=native[identity]
            records.append(measured_case(old['case'],24,s,identity,out,old))
    # Sensitivity controls on the ACTUAL pilot outputs, before any main run.
    base=out/'k_2_s0.certificate.json';cert=read(base);inp=out/'k_2_s0.input.json';pin=digest(inp)
    corrupt=deepcopy(cert);corrupt['runs'].pop();mp=out/'pilot_omitted_run.json';save(mp,corrupt)
    assert consume(inp,pin,mp)['envelope']['decision']['label']=='FAILED_CONTROL'
    corrupt=deepcopy(cert);corrupt['weighted_components'][0][1]+=1;mp=out/'pilot_false_component.json';save(mp,corrupt)
    assert consume(inp,pin,mp)['envelope']['decision']['label']=='FAILED_CONTROL'
    rows={r['row']['id']:r for r in records}
    for s in (0,3):
        assert rows[f'CONTEXT_SHORT_s{s}']['row']['R']>0==rows[f'CONTEXT_BREAK_s{s}']['row']['R']
        assert rows[f'SHARED_TWO_s{s}']['row']['largest']==4
        assert rows[f'COORDINATE_BREAK_s{s}']['row']['largest']==2
    # Separate cold/setup charge; no cold book/source cost exists. Forecast
    # all frozen Q*T window work with a per-unit upper rate measured on k1/2,
    # plus a fixed per-case charge measured across every pilot fixture.
    scaling_rows=[r for r in records if r['row']['id'].startswith('k_')]
    rate=max(r['total_cpu']/max(1,r['operations']['character_comparisons']*(24+int(r['row']['id'][-1]))) for r in scaling_rows)
    fixed=max(r['total_cpu'] for r in records)
    work=0
    for item in freeze['scaling']:
        case=scaling_input(freeze,item['k'],item['s']);a,b=map(len,case['bodies'])
        work+=(a*b-min(a,b))*(24+item['s'])
    # Native fixtures have fixed authenticated size. Use the slowest actual
    # native pilot chain for all sixteen, plus the same overhead per case.
    native_cost=max(r['total_cpu'] for r in records if not r['row']['id'].startswith('k_'))
    cold=cpu_used()-sum(r['total_cpu'] for r in records)
    # Main has full build+reverify+reference; independent empty rebuild does
    # reference+BFS+serialization, no more work than this full-chain allowance.
    raw=(rate*work+fixed*12+native_cost*16+fixed*16)*2+max(cold,0)*2
    forecast=2*raw  # explicit factor2 margin over main + empty rebuild
    remaining_cpu=600-ledger['used']-cpu_used()
    remaining_awake=9000-checkpoint('stage3_pilot_forecast')['awake_seconds']
    fits=forecast<remaining_cpu and forecast<remaining_awake
    result=dict(label='VALIDATOR_BOUND_COMPLETE' if fits else 'INSTRUMENT_WEAK/PILOT_TOO_SLOW',
        records=records,sensitivity_pass=True,pilot_mutants_rejected=2,
        context_effect=True,shared_size_effect=[4,2],
        fixed_case_cpu=fixed,warm_scaling_cpu_per_QT=rate,native_cpu_per_case=native_cost,
        cold_setup_and_pilot_control_cpu=cold,factor2_margin=True,forecast_main_plus_empty_cpu=forecast,
        remaining_inclusive_cpu=remaining_cpu,remaining_before_reserve=remaining_awake,
        domain='DETERMINISTIC_SUPPLIED_GEOMETRY_NOT_POPULATION',budget_pass=fits)
    save(D/'PILOT.json',result);finish_budget('pilot',ledger,begin)
    checkpoint('stage3_pilot_after');assert fits,'PILOT_TOO_SLOW'

def main():
    checkpoint('stage4_main_before');freeze=frozen();assert read(D/'PILOT.json')['budget_pass']
    ledger,begin=science_budget();out=G/'main';out.mkdir(exist_ok=False);records=[];bounds=[]
    for pin,old in locate_native():
        identity=old['id']+'_s'+str(old['s'])
        records.append(measured_case(old['case'],24,old['s'],identity,out,old))
        if old['id']=='UNKNOWN_RESIDUAL':
            payload=build_bounds(old['case'],24,old['s'],identity)
            bp=out/(identity+'.bounds.json');save(bp,payload)
            inp=out/(identity+'.input.json')
            assert consume_bounds(inp,digest(inp),bp)=='INPUT_LIMITED/INCOMPLETE'
            historical=old['unknown_bounds']
            for side in ('lower','upper'):
                assert all(payload[side][k]==historical[side][k] for k in ('R','largest'))
                assert payload[side]['edges']==historical[side+'_edges']
            bounds.append(payload)
    for item in freeze['scaling']:
        k,s=item['k'],item['s']
        records.append(measured_case(scaling_input(freeze,k,s),24,s,f'k_{k}_s{s}',out))
        assert cpu_used()+ledger['used']<600,'SCALING_INCLUSIVE_CPU_CAP'
    rows=[r['row'] for r in records];table=render(rows);(out/'TABLE.md').write_text(table);assert parse(table)==rows
    receipt=dict(certificates=28,native=16,scaling=12,records=records,masked_letter_bounds=bounds,
                 primary_character_comparisons=sum(r['operations']['character_comparisons'] for r in records),
                 exact_known_byte_graphs=28,metadata_complete=26,metadata_incomplete=2,
                 native_historical_all_equal=True,subset_completeness=False)
    save(out/'MAIN.json',receipt);save(D/'MAIN.json',receipt)
    finish_budget('main',ledger,begin);checkpoint('stage4_main_after')

def empty():
    checkpoint('stage5_empty_rebuild_before');freeze=frozen();ledger,begin=science_budget()
    out=G/'empty_rebuild';out.mkdir(exist_ok=False);records=[];rows=[]
    original=read(D/'MAIN.json');expected={r['row']['id']:r for r in original['records']}
    # No primary constructor/scan/graph/verify is executed in this branch.
    cases=[(old['id']+'_s'+str(old['s']),old['case'],24,old['s']) for pin,old in locate_native()]
    cases += [(f"k_{item['k']}_s{item['s']}",scaling(item['k'],item['s'],independent=True),24,item['s']) for item in freeze['scaling']]
    for identity,case,L,s in cases:
        assert sha(case)==expected[identity]['input_sha256']
        truth=oracle(case,L,s);refops=truth.pop('reference_operations')
        missing=any(x is None for row in case['provenance'] for x in row)
        # Independent explicit label; do not invoke the primary finalizer.
        label='INPUT_LIMITED/INCOMPLETE' if missing else 'VALIDATOR_BOUND_COMPLETE'
        cert=dict(schema='interval-incidence-v1',id=identity,input_sha256=sha(case),L=L,s=s,
            mode='FULL',graph_complete=True,metadata_complete=not missing,bound_kind='EXACT_KNOWN_BYTES',
            label=label,**truth)
        assert sha(cert)==expected[identity]['core_sha256'],('independent empty core',identity)
        save(out/(identity+'.certificate.json'),cert)
        row=dict(id=identity,label=label,**truth['metrics']);rows.append(row)
        records.append(dict(id=identity,core_sha256=sha(cert),reference_operations=refops))
        if missing:
            bounds=masked_bounds(case,L,s);save(out/(identity+'.bounds.json'),bounds)
            oldbound=next(b for b in original['masked_letter_bounds'] if b['id']==identity)
            for key in ('lower','upper','monotone_claims'):assert bounds[key]==oldbound[key]
        assert cpu_used()+ledger['used']<600,'SCALING_INCLUSIVE_CPU_CAP'
    # Independent table generation and parsing, including all unknown labels.
    fields=['id','R','J','M','largest','label']
    text='|id|R|J|M|largest|label|\n|---|---:|---:|---:|---:|---|\n'
    text+=''.join('|'+'|'.join(str(row[k]) for k in fields)+'|\n' for row in rows)
    (out/'TABLE.md').write_text(text)
    assert text==(G/'main/TABLE.md').read_text()
    parsed=[]
    for line in (out/'TABLE.md').read_text().splitlines()[2:]:
        p=line[1:-1].split('|');parsed.append(dict(id=p[0],R=int(p[1]),J=int(p[2]),M=int(p[3]),largest=int(p[4]),label=p[5]))
    assert parsed==rows==[r['row'] for r in original['records']]
    save(D/'REBUILD.json',dict(certificates=len(records),core_hashes_all_equal=True,
         table_bytes_equal=True,all_literal_and_final_provenance_rebuilt=True,records=records,
         masked_bounds_independently_rebuilt=2,primary_scanner_called=False))
    finish_budget('empty',ledger,begin);checkpoint('stage5_empty_rebuild_after')

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='pilot':pilot()
    elif mode=='main':main()
    elif mode=='empty':empty()
    else:raise ValueError(mode)
