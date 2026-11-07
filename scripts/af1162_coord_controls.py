"""Replay both synthetic coordinate controls through the extra exact front end."""
from af1162_experiment import *
clock('stage3_coordinate_encoding_controls_start')
rows=[]
for kind,want in [('hidden_coordinate','SAT'),('provably_false','UNSAT')]:
    spec=read(G/f'inputs/coord_control_{kind}.json');spec['seconds']=119;spec['all_references']=True
    row=call('scripts/af1162_coord_linear.py',spec,120,f'coord_linear_v2_control_{kind}',False)
    if row['result']['status']=='CAPPED':
        spec['seconds']=599;row=call('scripts/af1162_coord_linear.py',spec,600,f'coord_linear_v2_control_{kind}_rerun',False)
    assert row['result']['status']==want,('FAILED_CONTROL',kind,row)
    rows.append(dict(kind=kind,expected=want,**row))
write(R/'AFFCOORD_EXACT_CONTROLS1162.json',dict(status='PASS',rows=rows,code=pin(ROOT/'scripts/af1162_coord_linear.py'),scope='Same hidden83coordinate positive and provablyfalse control as originalCP; all82branchtracesreplayed. No target data loaded.'))
clock('stage3_coordinate_encoding_controls_complete')
