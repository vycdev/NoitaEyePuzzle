import json
from fractions import Fraction
import kernel797 as K
SCOPE='IID_UNIFORM32_REFERENCE_ONLY'
def finalizer(s):
    if s.get('failed_control'):return 'FAILED_CONTROL'
    if s.get('late_control'):return 'CONTROL_ORDER_MISSED'
    if s.get('input_missing'):return 'INPUT_LIMITED'
    if s.get('incomplete'):return 'INCOMPLETE'
    if s.get('weak'):return 'INSTRUMENT_WEAK'
    if s.get('slow'):return 'PILOT_TOO_SLOW'
    if s.get('native_not_measured'):return 'REFERENCE_PARTIAL'
    return 'REFERENCE_COMPLETE'
def table(name,nums,status=None,cap=100000):
    return dict(name=name,domain=status or 'VALID',scope=SCOPE,seeded='PARTIAL',
       family_points=0,actual_key_bits=0,recovery_credit=0,
       letters=[dict(letter=a,numerator=str(n),denominator=str(K.DEN),**K.bounds(n,cap=cap)) for a,n in enumerate(nums)] if nums is not None else [],cap_count=cap)
def render(rows,state):
    out=['# Exact acceptance reference',f'Label: {finalizer(state)}',f'Scope: {SCOPE}','Seeded: PARTIAL','Credits: 0 / 0 / 0',
         '|name|domain|letter|numerator|denominator|p lower|p upper|cap lower|cap upper|failure lower|failure upper|',
         '|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    for row in rows:
        assert row['scope']==SCOPE and row['seeded']=='PARTIAL'
        assert (row['family_points'],row['actual_key_bits'],row['recovery_credit'])==(0,0,0)
        if not row['letters']:out.append('|'+ '|'.join([row['name'],row['domain'],'NA']+['NA']*8)+'|')
        for v in row['letters']:
            vals=[row['name'],row['domain'],str(v['letter']),v['numerator'],v['denominator'],*v['p'],*v['cap'],*v['cap_failure']]
            out.append('|'+ '|'.join(vals)+'|')
    return '\n'.join(out)+'\n'
def parse_rendered(s):
    lines=s.splitlines();assert lines[0]=='# Exact acceptance reference'
    assert lines[2]=='Scope: '+SCOPE and lines[3]=='Seeded: PARTIAL' and lines[4]=='Credits: 0 / 0 / 0'
    cells=[]
    for line in lines[7:]:
        if not line:continue
        v=line.split('|')[1:-1];assert len(v)==11
        cells.append(v)
    return lines[1].removeprefix('Label: '),cells
