import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from finalize756 import *
x=load(P/'CONTROL_LEDGER.json');k='exact_mask_13runs_overshoot_2x2';x['items'][k]['scope']='VERIFIED mask,13-run and overshoot point counts; Stage6 common-band2x2 NOT_APPLICABLE_EMPTY_MENU';save('CONTROL_LEDGER.json',x)
c=load(P/'CONTROL_CHECKLIST.json');c['items'][k]=x['items'][k];save('CONTROL_CHECKLIST.json',c)
r=load(P/'REPAIRS.json');r['bookkeeping'].append('Grouped census checklist clarifies that masks/runs/overshoot were verified, while Stage6 common-band2x2 is NOT_APPLICABLE after empty menu; no measured value changes.');save('REPAIRS.json',r);seal()
z=finalizer(list(stream(G/'menu/rows.jsonl')),None,expected=load(G/'menu/expected.json'));save('VERDICT.json',z);assert z['label']=='NO_ELIGIBLE_ARM'
p=ROOT/'notes/MARATHON38_20261031.md';p.write_text(p.read_text()+'\nFinal checklist bookkeeping clarifies that mask/run/overshoot counts are verified and the unrun Stage6 common-band2x2 is explicitly inapplicable; no measured value or verdict changes.\n')
