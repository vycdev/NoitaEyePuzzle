"""Independently recompute strict16-equivalent authorization after pilot."""
import json
from runtime import ROOT,entry,clock,write,FEES,FIXED,LIMIT,FIELDS
from accounting_check import inspect

if __name__=='__main__':
    entry();clock('authorize_main:before');static=inspect()
    for name in ('cold_a','cold_b','mutant1','mutant2'):
        rec=json.loads((ROOT/(name.upper()+'.json')).read_bytes())
        assert rec['status']=='COMPLETE' and rec['C']['ok'] and len(rec['seal'])==9
        meters=json.loads((ROOT/'generated'/name/'meters.json').read_bytes())
        assert len(meters)==10 and all(m['status']=='COMPLETE' and m['measured_cpu']<=m['charged']['cpu'] for m in meters)
    assert json.loads((ROOT/'CONTROLS.json').read_bytes())['status']=='PASS'
    assert json.loads((ROOT/'COMPARE_COLD_A_COLD_B.json').read_bytes())['status']=='PASS'
    spent=[0]*5
    for name in ('cold_a','cold_b','mutant1','mutant2'):
        for m in json.loads((ROOT/'generated'/name/'meters.json').read_bytes()):
            for j,k in enumerate(FIELDS):spent[j]+=m['charged'][k]
    unit=[sum(f[j] for f in FEES.values()) for j in range(5)]
    # All fixed/delivery remains reserved, even though some was already done.
    future=[spent[j]+2*2*unit[j]+8*unit[j]+FIXED[j] for j in range(5)]
    assert future==static['pre_main_16'] and all(x<=y for x,y in zip(future,LIMIT))
    assert not (ROOT/'generated/main_a').exists() and not (ROOT/'generated/main_b').exists()
    write(ROOT/'MAIN_AUTHORIZATION.json',{'status':'PASS','actual_spent_full_fees':spent,'twice_remaining':4,
        'still_unused_equivalents':8,'remaining_fixed_reserved_in_full':FIXED,'forecast':future,'limits':LIMIT,
        'components_pass':True,'utc':clock('authorize_main:checkpoint')})
    print(json.dumps({'status':'PASS','forecast':future,'unused':8}))
