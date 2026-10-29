"""Post-seal distinct-target audit, supplementing the varied structural plants.

The original32 structural cases span30 distinct output masks. This audit makes
the stronger32-distinct-target interpretation explicit; it is not relabelled
as a pre-seal control or a blind test.
"""
import json
import random
from study import ROOT,GEN,SEED,clock,save,spec,physical_target,build

def main():
    clock('before supplementary distinct-target audit')
    edits=[[j] for j in range(25,50)]+[[j,j+1] for j in range(25,32)]
    random.Random(SEED).shuffle(edits)
    targets=[physical_target(e,49,1,'UPDATED') for e in edits]
    assert len(targets)==len(set(targets))==32
    specs=[]
    for i,t in enumerate(targets):
        specs.append(spec(f'distinct_feasible_{i}',49,24,1,'UPDATED',t))
        specs.append(spec(f'distinct_impossible_{i}',49,24,1,'UPDATED',t|1))
    for s in specs[:]:
        specs.append(spec(s['id']+'_shift',49,24,1,'UPDATED',(s['target']<<1)&((1<<49)-1)))
    result=build(specs,GEN/'distinct_controls',GEN/'distinct_control_masks')
    cells=json.loads((GEN/'distinct_controls'/'CELLS.json').read_text())
    assert all((c['count']>0)==('impossible' not in c['id']) for c in cells)
    assert len({c['target'] for c in cells if c['id'].startswith('distinct_impossible_') and not c['id'].endswith('_shift')})==32
    save(ROOT/'DISTINCT_CONTROLS.json',{'status':'PASS','namespace':SEED,'stage':'post-seal supplementary audit',
                                      'original_structural_cases_per_class':32,'original_distinct_targets_per_class':30,
                                      'new_distinct_feasible_targets':32,'new_distinct_impossible_targets':32,
                                      'one_tick_shift_cells':64,'validation':result['validation'],
                                      'enumeration_seconds':result['enumeration_seconds']})
    clock('checkpoint supplementary distinct-target audit');print(json.dumps(result['validation']))

if __name__=='__main__':main()
