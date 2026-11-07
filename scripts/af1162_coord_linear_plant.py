"""Exercise the row-certificate rejection, then synthetic plant companion."""
from af1162_experiment import *
clock('stage2_commutator_companion_start')
negative=dict(maps=[[[0,1],[1,0],[2,2],[3,3]],[[0,0],[1,2],[2,1],[3,3]]],seconds=119)
control=call('scripts/af1162_coord_linear.py',negative,120,'coord_commutator_false',False)
assert control['result']['status']=='UNSAT' and control['result']['encoding']=='COMMUTATOR_ROW_CERTIFICATE',('FAILED_CONTROL',control)
write(R/'COMMUTATOR_CERTIFICATE_CONTROL1162.json',dict(status='PASS',control=control,proof='Two swaps each fixing two labels cannot both be affine; their commutator rows force distinct coordinates equal. Every signed path and the final row combination are independently replayed.'))
spec=read(G/'inputs/PROJECTIVE13_AFFCOORD_plant0.json');spec['seconds']=598
row=call('scripts/af1162_coord_linear.py',spec,600,'PROJECTIVE13_AFFCOORD_plant0_commutator',False)
write(R/'AFFCOORD_LINEAR_COMPANION1162.json',dict(design='PROJECTIVE13',case=0,plant=row,scope='Synthetic method development; originalandallreferencecalls retained. Exact same coordinate condition; noplaintextrecovery/gatecredit.'))
clock('stage2_commutator_companion_complete',status=row['result']['status'])
