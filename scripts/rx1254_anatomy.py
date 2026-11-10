"""Post-seal description of the frozen decimator, no new solver/proposal run."""
from rx1254_pilot import queried
from rx1254_soft import row_choices
from rx1254_common import *
import numpy as np

def main():
 clock('stage2_postseal_anatomy');seal=read(R/'SEAL_SIGNAL1254.json');rows=[]
 for r in seal['rows']:
  if r['control'] or r['k']!=16:continue
  fixture=r['fixture'];p=read(ROOT/fixture['path']);cohort=read(ROOT/'results/tcwall_1249_20261110/INPUTS_old_k16_pilot.json');case=next(c for c in cohort['cases'] if c['input']==fixture);a=read(ROOT/case['answer']['path']);queries=queried(p,a);probs=np.load(ROOT/r['marginals']['path']);choices=[x for x in row_choices(probs,queries) if x['confidence']>=.55][:384];selected=collections.Counter(x['letter'] for x in choices);hits=[x for x in choices if x['row'] in queries[x['letter']]];moves=[x for x in hits if a['T'][x['letter']][x['row']]!=x['row']];allmoved=sum(a['T'][j][q]!=q for j,qs in queries.items() for q in qs);out=read(ROOT/r['output']['path']);rows.append(dict(tag=r['tag'],selected=len(choices),selected_queried_rows=len(hits),selected_queried_moved_rows=len(moves),total_queried_rows=sum(map(len,queries.values())),total_queried_moved_rows=allmoved,per_letter_selected=dict(selected),unused_selected=sum(v for j,v in selected.items() if not queries[j]),minimum_selected_confidence=min(x['confidence'] for x in choices),no_SAT_core=out['decimation']['first_SAT_conflict_depth'] is None,exact_active_observations=out['progress']['word_equations'],timing=out['timing']))
 dump('SELECTION_ANATOMY1254',dict(utc=utc(),rows=rows,scope='Post-seal inspection of frozen384-row selection; no full-table rounding or new solver output attempted.'))
 print(json.dumps(rows,indent=2))
if __name__=='__main__':main()
