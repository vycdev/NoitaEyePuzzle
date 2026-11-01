"""Frozen production/report/parser/consumer and end-to-end fault recipes."""
import copy
import hashlib
import json
from itertools import combinations
import algebra as A
import physical as B
import consumer as C

def encoded(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()+b'\n'

def package(obj):
    totals={k:0 for k in ('pairs','witnesses','transport','labels','rotations','collisions')}
    for c in obj['cells']:
        totals['pairs']+=len(c['rows'])
        totals['witnesses']+=sum(not r['transport'] for r in c['rows'])
        totals['transport']+=sum(r['transport'] for r in c['rows'])
        totals['labels']+=sum(2*r['length'] for r in c['rows'])
        totals['rotations']+=sum(len(x) for x in c['rotations'])
        totals['collisions']+=len(c['collisions'])
    label='PILOT_COMPLETE' if obj['pilot'] else 'CENTRALIZER_AND_COPY_WITNESS_COMPLETE'
    raw=encoded(obj);decision=encoded(dict(label=label,totals=totals,eye_access=False))
    report=('COPY_TRANSPORT_V1\nsha256='+hashlib.sha256(raw).hexdigest()+'\nlabel='+label+
            '\npairs='+str(totals['pairs'])+'\nwitnesses='+str(totals['witnesses'])+'\n').encode()
    return dict(object=raw,report=report,decision=decision)

def route(obj,expected=None,report_fault=False):
    files=package(obj)
    if report_fault:files['report']=files['report'].replace(b'pairs=',b'pairz=')
    receipt=C.consume(files['object'],files['report'],files['decision'],expected)
    files['consumer']=encoded(receipt)
    return files

def fixture(shift=False):
    spec=dict(id='shift-control' if shift else '7-5-3',p=None if shift else 7,
              n=5,menus=[[1,2 if shift else 3]],b=2 if shift else 3)
    table={b:[(x+b)%5 for x in range(5)] for b in (1,2)} if shift else A.bank(7,5,(1,3))
    c=dict(**spec,maps=[[b,table[b]] for b in sorted(table)],
           rotations=[A.rotations(table,spec['menus'][0],5)],
           collisions=[[x,a,b] for a,b in combinations(sorted(table),2) for x in range(5)
                       if table[a][x]==table[b][x]],naming=list(range(5)),
           rows=[A.row(table,5,spec['b'],s,t) for s,t in combinations(range(5),2)])
    c['universal_all_pairs']=all(r[1] for r in c['rotations'][0])
    return dict(version=1,pilot=False,capped=False,disagreement=False,cells=[c]),[spec]

def controls():
    obj,expected=fixture();base=route(obj,expected)
    # Independent raw cycle/deletion companion, before any generic byte oracle.
    c=obj['cells'][0];table={b:B.deleted(7,5,b) for b in (1,3)}
    independent=copy.deepcopy(obj)
    independent['cells'][0]['rows']=[B.observe(table,5,3,s,t) for s,t in combinations(range(5),2)]
    alt=route(independent,expected)
    assert base==alt
    shifted,se=fixture(True);route(shifted,se)
    assert shifted['cells'][0]['universal_all_pairs']
    named=copy.deepcopy(obj);names=['quartz','blue','omega','7','leaf']
    named['cells'][0]['naming']=names
    for r in named['cells'][0]['rows']:
        r['traces']=[[names[x] for x in trace] for trace in r['traces']]
    route(named,expected)
    receipts=[]
    faults=('false_commuting','virtual_start','fitted_universal','omitted_pair','omitted_zero',
            'broken_index','altered_report','suppressed_disagreement','cap_exact','false_partition')
    reasons=('false_commuting','virtual_start_emitted','fitted_promoted_universal','omitted_pair_zero',
             'map_coverage_zero','broken_witness_index','altered_report','suppressed_disagreement',
             'cap_called_exact','partition')
    for fault,wanted in zip(faults,reasons):
        bad=copy.deepcopy(obj);cell=bad['cells'][0];r=next(r for r in cell['rows'] if not r['transport'])
        if fault=='false_commuting':cell['rotations'][0][1]=[1,True,None]
        elif fault=='virtual_start':
            for start,trace in zip(r['pair'],r['traces']):trace.insert(0,start)
            r['partitions']=[C.equality(x) for x in r['traces']]
        elif fault=='fitted_universal':cell['universal_all_pairs']=True
        elif fault=='omitted_pair':cell['rows'].pop(0)
        elif fault=='omitted_zero':cell['maps'][0][1].pop(0)
        elif fault=='broken_index':r['index']=(r['index']+1)%5
        elif fault=='suppressed_disagreement':bad['disagreement']=True
        elif fault=='cap_exact':bad['capped']=True
        elif fault=='false_partition':r['partitions'][1]=r['partitions'][0][:]
        try:route(bad,expected,report_fault=fault=='altered_report')
        except ValueError as error:
            assert str(error)==wanted,(fault,str(error),wanted)
            receipts.append(dict(fault=fault,rejected_by_final_consumer=str(error),
                                 sensitivity='theorem-interface/integrity' if fault in
                                 ('fitted_universal','suppressed_disagreement','cap_exact') else 'artifact-semantic/integrity'))
        else:raise AssertionError('fault accepted: '+fault)
    # Algebraic exceptions and short finite match are explicit, no word search.
    composite=[1,0,3,2]
    assert all(composite[(x+2)%4]==(composite[x]+2)%4 for x in range(4))
    assert any(composite[(x+1)%4]!=(composite[x]+1)%4 for x in range(4))
    assert all(C.equality([x])==[0] for x in range(5))
    return dict(accepted=True,faults=receipts,legal_companions=2,baseline_routes=2,
                generic_oracle_after_consumer=True,composite_exception_checked=True,
                one_symbol_fitted_example=True,physical_rows_bound=4200,
                inclusive_labels_charged=12000,complete_catalogues=0)

def pilot():
    from time import process_time
    runs=[];files=[]
    for builder in (A.build,B.build):
        start=process_time();obj,cost=builder(True);out=route(obj)
        elapsed=process_time()-start
        native=obj['cells'][0]
        assert not native['universal_all_pairs'],'false universal transport survives'
        assert all(not r['transport'] and r['partitions'][0]!=r['partitions'][1]
                   for r in native['rows']),'false finite equality survives'
        runs.append(dict(total_cpu=elapsed,**cost,totals=C.load(out['consumer'])['totals']))
        files.append(out)
    assert files[0]==files[1], 'PILOT_DISAGREEMENT'
    return dict(accepted=True,observers=runs,pairs=[list(x) for x in A.PILOT_PAIRS],
                false_claims_refuted=['universal transport from distinct states','equal partitions on constructed words'],
                exact_output_bytes=sum(len(v) for v in files[0].values()),complete_catalogues=2)
