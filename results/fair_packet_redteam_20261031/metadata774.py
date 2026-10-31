print('774_METADATA_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common774 import *
from consumers774 import CELLS
import statistics
cohort=read('COHORT.json');census=read('CENSUS_UNGRADED.json');assert len(census)==32 and all(r['status']=='COMPLETE' for r in census);out={}
for cell in CELLS:
 cs=sorted([r for r in census if r['cell']==cell],key=lambda r:r['tag']);ss=[r for r in cohort if r['fresh'] and r['cell']==cell];assert len(cs)==len(ss)==8
 bs=[b for r in cs for b in read(r['output'])['binding_census']]
 out[cell]=dict(labels=[r['labels'] for r in sorted(ss,key=lambda r:r['tag'])],unique=[r['unique_classes'] for r in cs],median_unique=statistics.median(r['unique_classes'] for r in cs),source_positive=sum(r['source_positive'] for r in cs),full_depth=sum(r['full_depth'] for r in cs),binding_draws=len(bs),all_binding_classes=sum(b['source_classes'] for b in bs),first_binding_positive=sum(b['first_positive'] for b in bs),binding_capped=sum(b['capped'] for b in bs))
dial={}
for r in read('K0_DIAL_AUDIT.json')['rows']:
 a=dial.setdefault(r['dial'],dict(core_counts=set(),effective_distances=set(),nominal_pair_matches=0,core_matches=0,letters=0));a['core_counts'].update(r['tests']['core_pairs']['recipe_counts']);a['effective_distances'].update(r['tests']['core_pairs']['effective_transposition_distances']);a['nominal_pair_matches']+=r['tests']['pairs']['action_matches'];a['core_matches']+=r['tests']['core_pairs']['action_matches'];a['letters']+=r['a']
for r in dial.values():r['core_counts']=sorted(r['core_counts']);r['effective_distances']=sorted(r['effective_distances'])
result=dict(cells=out,K0_dials=dial,truth_read=False,all32_census_outputs_already_sealed=True);save('PREGRADING_METADATA.json',result);print(json.dumps(result,indent=2),flush=True)
