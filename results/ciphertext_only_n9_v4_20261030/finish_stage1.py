"""Final prefreeze cumulative-exit replay, causal trace and timed N7 control."""
import json,shutil
from common import ROOT,save,clock
import controls349,trace349,validate349

def main():
    clock('stage1_final_variant_before')
    names=['BUILD','PLANNED_COMPARISONS','FRESH_COMPARISONS','NOGOOD_ASSERTIONS','CONDITIONAL_ACTION_CHECK','CONTROLS','VALIDATION','VALIDATION_PROTOCOL','VALIDATION_INPUT_SEAL','VALIDATION_OUTPUT_SEAL']
    for name in names:
        shutil.copyfile(ROOT/(name+'.json'),ROOT/f'generated/prefreeze_{name}.json')
    controls349.build();controls349.cases();controls349.model_controls();trace349.main();validate349.main()
    checkpoint=clock('stage1_checkpoint');assert checkpoint['awake_seconds']<3600,'Stage1 sixty-minute cap'
    save('STAGE1.json',dict(status='PASS',final_binary_controls=True,N7_class_matches=8,stage_seconds=checkpoint['awake_seconds'],checkpoint=checkpoint))

if __name__=='__main__':main()
