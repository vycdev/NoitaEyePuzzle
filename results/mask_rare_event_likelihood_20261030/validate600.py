"""Verify completed controls after the binding control stop; no family cells."""
import collections,sys
from engine600 import *
from controls600 import finite_controls,iid_controls,finalizer_controls
from finalizer600 import real_finalizer

def scientific(x):
    if isinstance(x,dict):return {k:scientific(v) for k,v in x.items() if k not in ('seconds','utc','elapsed_s','remaining_s')}
    if isinstance(x,list):return [scientific(v) for v in x]
    return x

def validate():
    clock('validation_start_after_failed_control')
    # The real finalizer handles an empty, deliberately gated family-row stream.
    out=G/'replay'
    if out.exists():raise FileExistsError('empty-directory replay destination exists')
    out.mkdir()
    (out/'family_rows.jsonl').write_text('')
    result=real_finalizer(out/'family_rows.jsonl',control_pass=False,power_pass=False)
    assert result==dict(table={},ratios={},decision=dict(verdict='FAILED_CONTROL',weights={}))
    save(P/'VERDICT.json',dict(**result['decision'],reason='Independent physical K0-key T1 control:32/32 extinct; mean0 fails within0.5decades of iid benchmark.',
                             pilot='NOT_RUN_BINDING_CONTROL_STOP',main='NOT_RUN_BINDING_CONTROL_STOP',family_table=result['table'],ratios=result['ratios']))
    original=json.loads((G/'independent_keys_rows.json').read_text());bs=books();replayed=[]
    for i in range(8):
        book=bs[i%len(bs)];seed=600060000+i;op,_=book.opening(seed)
        k=family(make_core(seed,book.A),'K0');other=family(make_core(seed+10000,book.A),'K0')
        for rep in (0,1):
            row=smc(k,book,op,'S1','T1',4096,seed+rep*1000,independent_key=other)
            assert canonical(scientific(row))==canonical(scientific(original[2*i+rep]))
            replayed.append(scientific(row))
    save(out/'physical8.json',replayed)
    # Rebuild all compact control summaries from the serialized raw inner rows.
    direct_rows=json.loads((G/'direct_smc_rows.json').read_text());direct=json.loads((P/'CONTROL_DIRECT.json').read_text())
    for lang in ('en','fi'):
        vals=[x['estimate'] for x in direct_rows if x['control']=='K0single' and x['language']==lang]
        assert float(np.mean(vals))==direct['K0_'+lang]['smc_mean']
    assert float(np.mean([x['estimate'] for x in direct_rows if x['control']=='LF4k2']))==direct['LF4_CORE8']['smc_mean']
    physical=json.loads((P/'CONTROL_INDEPENDENT_KEYS.json').read_text())
    assert float(np.mean([x['estimate'] for x in original]))==physical['mean']
    # Full scientific finite, analytic and verdict-table reconstruction, unchanged seeds.
    before={name:json.loads((P/name).read_text()) for name in ('CONTROL_FINITE.json','CONTROL_ANALYTIC.json','CONTROL_FINALIZER.json')}
    again={'CONTROL_FINITE.json':finite_controls(),'CONTROL_ANALYTIC.json':iid_controls(),'CONTROL_FINALIZER.json':finalizer_controls()}
    for name in before:assert canonical(before[name])==canonical(again[name]),name
    # Canonical comparison of the actual failed-control finalizer a second time.
    again_final=real_finalizer(out/'family_rows.jsonl',control_pass=False,power_pass=False)
    assert canonical(result)==canonical(again_final)
    save(P/'REPLAY.json',dict(status='PASS',empty_directory=str(out.relative_to(P)),outer_units=8,inner_systems=16,
        scope='Completed independent-key control. The binding stop prohibits the requested8outer family/cell replay; no family cell was generated.',
        canonical_physical_rows=True,finite_analytic_finalizer_tables_rebuilt=True,direct_compact_rows_reduced=True,
        real_failed_control_output_rebuilt=True,wall_times_excluded=True,
        extinction_ticks_zero_based=dict(collections.Counter(x['dead_tick'] for x in original))))
    # Every requested family/cell row exists administratively and is explicitly unmeasured.
    availability=[dict(family=f,language=l,cell=c,log10_probability=None,interval=None,extinction=None,
                       stage_cost=None,mechanism=None,status='NOT_RUN_BINDING_CONTROL_STOP')
                  for f in ('K0','LF4-TC6','QT_TC6_3') for l in ('en','fi') for c in ('T1/S1','T1/S2','T2/S2','T3/S2')]
    save(P/'FAMILY_AVAILABILITY.json',availability)
    code=[*P.glob('*.py'),*P.glob('*.cjs'),*P.glob('reference/*')]
    save(P/'CODE_SEAL.json',[dict(path=str(f.relative_to(P)),bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest()) for f in sorted(code) if f.is_file()])
    clock('validation_complete',replayed_outer=8,canonical_agreement=True)

if __name__=='__main__':validate()
