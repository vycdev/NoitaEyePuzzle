"""Verify the exact supplied-name1256 pilot input, without old answer access."""
from nm1260_solver import *

def main():
 clock('stage1_exact1256input');ctrl=read(R/'CONTROLS1260.json');ladder=read(R/'LADDER_CONTROLS1260.json')['rows'];assert len(ladder)==6 and all(read(ROOT/r['output']['path'])['keys'] for r in ladder),'NAMES_UNKNOWN_QUALIFICATION_FAILED'
 source=ROOT/'generated/rd1256/inputs/pilot26_plant1_FI.json';expected=next(c['input'] for c in read(ROOT/'results/tcround_1256_20261110/INPUTS_pilot26.json')['cases'] if c['tag']=='pilot26_plant1_FI');assert pin(source)==expected
 # The already-started controller had loaded its earlier fresh-development
 # adapter. Preserve that probe, and perform the specifically requested pin.
 prior=ctrl.get('supplied_names_k26');dump('SUPPLIED_NAME_ADAPTER1260',dict(utc=utc(),prior_development=prior,requested_input=expected,explanation='Controller loaded before the adapter was corrected to the exact1256pilot. The extra fresh supplied-name probe is development only; required compatibility is established only by the pinned input below.'))
 out,row=launch('pinned1256_names_k26',read(source));row['exact1256input']=expected;ctrl.update(status='PASS' if out['keys'] else 'FAIL',supplied_names_k26=row,extra_fresh_supplied_names_probe=prior,stop=None if out['keys'] else 'Exact1256 supplied-name pilot returned no legal key');dump('CONTROLS1260',ctrl);checkpoint('Stage1 exact1256 supplied-name input replay completed')

if __name__=='__main__':main()
