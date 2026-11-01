from common801 import *
from validate801 import oracle
import re

checkpoint('stage5_final_check_before')
cat=read(D/'CATALOGUE.json');native=read(D/'NATIVE.json');controls=read(D/'CONTROLS.json')
note=(ROOT/'notes/DONOR_CONTEXT_THEOREM_20261101.md').read_text()
for marker,rows in (('CATALOGUE',cat['rows']),('NATIVE',native['rows'])):
    table=note.split(f'<!-- {marker}_TABLE -->\n')[1].split(f'<!-- END_{marker}_TABLE -->')[0]
    parsed=parse(table)
    assert parsed==[{k:r[k] for k in ('id','R','J','M','largest','label')} for r in rows]
assert f"**{cat['evaluations']} evaluations / {cat['constructs']} constructions**" in note
assert f"**{native['certificates']} certificates / {native['witnesses']} named witnesses**" in note
assert f"**{controls['fixtures']} fixtures / {len(controls['mutants'])} rejected mutants / {controls['finalizer_states']} finalizer states**" in note
pilot=read(D/'PILOT.json');replay=read(D/'REPLAY.json')
for number in (pilot['elapsed_seconds'],pilot['forecast_full_plus_empty_factor2_seconds'],
               cat['elapsed_seconds'],replay['catalogue']['elapsed_seconds']):
    assert f'{number:.6f}s' in note
nonempty=next(r for r in cat['rows'] if r['id']=='2:L3:s0')
assert f"context edges occur in{nonempty['context_cases']} evaluations" in note
assert f"shared-coordinate edges in{nonempty['shared_cases']}" in note
assert f"forced/literal partitions differ in{nonempty['forced_literal_different']}" in note
assert f"mixed/order-dependent evaluations number{nonempty['mixed_cases']}" in note
assert nonempty['mixed_cases']==nonempty['order_dependent_cases']
assert f"{read(D/'ORDER_SUMMARY.json')['any_order_dependence']} order-dependent evaluations" in note
constants=read(D/'EXTRACTION.json')['native_constants']
assert len(constants['LENGTHS'])==9 and len(constants['PREFIX'])==36
assert f"bodies total{sum(constants['LENGTHS'])} positions" in note
nr={r['id']:r for r in native['rows']}
assert [nr[f'SHARED_TWO:s{s}']['J'] for s in (0,3)]==[27,24]
assert all(nr[f'SHARED_TWO:s{s}']['M']==6 and nr[f'SHARED_TWO:s{s}']['largest']==4 for s in (0,3))
assert all(nr[f'COORDINATE_BREAK:s{s}']['M']==2 and nr[f'COORDINATE_BREAK:s{s}']['largest']==2 for s in (0,3))
assert [nr[f'PERIODIC_BOUNDARY:s{s}']['largest'] for s in (0,3)]==[80,74]
assert [nr[f'UNKNOWN_RESIDUAL:s{s}']['unknown_bounds']['upper']['R'] for s in (0,3)]==[54,48]
assert native['legal_geometry']==5 and native['certificates']==16
assert 'five named' in note.lower() and 'largest80/74' in note and 'R in[0,54]' in note and '[0,48]' in note
freeze=read(D/'DOMAIN_FREEZE.json')
for pin in freeze['files']:assert digest(pin['path'])==pin
promotions=0
for name in ('CONTEXT_SHORT','CONTEXT_BREAK','SHARED_TWO','COORDINATE_BREAK',
             'CLIPPED_CONTEXT','OVERWRITE_CONTEXT','PERIODIC_BOUNDARY','UNKNOWN_RESIDUAL'):
    for s in (0,3):
        cert=read(G/f'native/{name}_s{s}.json');case=cert['case'];text=case['bodies'];tags=case['provenance']
        truth=oracle(case,24,s);expected=[]
        for i in range(len(text)):
            for j in range(i+1,len(text)):
                for p,x in enumerate(tags[i]):
                    for q,y in enumerate(tags[j]):
                        if p==q or not x or not y or x['kind']!=y['kind'] or x['kind']!='donor':continue
                        if (x['donor'],x['column'])!=(y['donor'],y['column']):continue
                        d=x['donor'];c=x['column']
                        def same(t):
                            if not(0<=p+t<len(text[i]) and 0<=q+t<len(text[j])):return False
                            a,b=tags[i][p+t],tags[j][q+t]
                            return (a and b and a['kind']==b['kind']=='donor'
                              and a['donor']==b['donor']==d and a['column']==b['column']==c+t)
                        if same(-1):continue
                        n=1
                        while same(n):n+=1
                        if n>=24+s:continue
                        admitted=sum(((i,p+t),(j,q+t)) in truth['edges'] for t in range(n))
                        if not admitted:continue
                        alpha=0;beta=0
                        while p-alpha>0 and q-alpha>0 and text[i][p-alpha-1]==text[j][q-alpha-1]:alpha+=1
                        while p+n+beta<len(text[i]) and q+n+beta<len(text[j]) and text[i][p+n+beta]==text[j][q+n+beta]:beta+=1
                        expected.append([i,j,q-p,p,p+n,alpha,beta,admitted])
        assert sorted(expected)==cert['promotions']
        promotions+=len(expected)
assert read(D/'PRESERVATION.json')['all_unchanged']
save(D/'FINAL_CHECK.json',dict(pass_all=True,rendered_rows=24,promotion_certificates=promotions,
   all_report_numbers_bound_to_receipts=True,frozen_implementation_bytes_unchanged=True,
   all_native_promotions_independently_recomputed=True,late_required_control=False))
checkpoint('stage5_final_check_after')
