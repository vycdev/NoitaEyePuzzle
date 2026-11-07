"""Synthetic-only all-reference coordinate companion; no gate credit."""
from af1162_experiment import *
clock('stage2_coordinate_companion_start')
subprocess.run([PY,str(ROOT/'scripts/af1162_coord_controls.py')],check=True)
spec=read(G/'inputs/PROJECTIVE13_AFFCOORD_plant0.json');spec.update(all_references=True,seconds=598)
row=call('scripts/af1162_coord_exact.py',spec,600,'PROJECTIVE13_AFFCOORD_plant0_allrefs',False)
write(R/'AFFCOORD_COMPANION1162.json',dict(design='PROJECTIVE13',case=0,plant=row,method='Every moved reference passage, in decreasingedgecount/stableindexorder;82nonzeromultipliersperreference;everytracereplayed;CPfallbackwithinremaining600sbudget.',scope='Post-ladder synthetic method development only; initialcallverdictretained,noplaintext/gatecredit.Conditionunchanged.Eyemethodwillbefrozenbeforeimport.'))
clock('stage2_coordinate_companion_complete',status=row['result']['status'])
