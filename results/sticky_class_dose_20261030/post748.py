"""Log one no-value inspection fix and rebuild final tables with the sealed count."""
from common748 import *
from final748 import write_ledger,report
from study748 import resamples
import numpy as np

def run():
    clock('post_main_metadata_before');oldstate=load(P/'CONTROL_LEDGER.json');rep=load(P/'REPAIRS.json')
    rep['post_main_no_value'].append(dict(stage='read-only headline inspection after all4608main rows',error='The inspector assumed every name in frozen report order had an allocated main group. R63 is pilot-only, so looking up R_6_3/all raised KeyError.',fix='Skip absent groups, as the unchanged production Markdown renderer already does.',measurement_values_changed=False,verdict_code_changed=False,redraw_required=False))
    save('REPAIRS.json',rep);oldstate['repairs']=rep;write_ledger(oldstate)
    selected=load(P/'SELECTION.json')['selected'];records=[]
    for stage,arms in [('pilot',['K0','R_6_3',*selected]),('main',['K0',*selected])]:
        rows=list(stream(G/stage/'rows.jsonl'));js=load(G/stage/'jobs.json');old=load(P/(stage.upper()+'.json'));md=(P/(stage.upper()+'.md')).read_text();new=report(rows,selected,name=stage.upper(),allocation=js)
        assert {k:v for k,v in old.items() if k!='state'}=={k:v for k,v in new.items() if k!='state'};assert md==(P/(stage.upper()+'.md')).read_text()
        empty=G/(stage+'_post_metadata_empty');empty.mkdir(exist_ok=False);rebuilt=report(json.loads(canonical(rows)),selected,empty,stage.upper(),allocation=js);assert rebuilt==new
        b=resamples(rows,arms,empty);assert b==load(P/(stage.upper()+'_BOOTSTRAP.json'));assert np.array_equal(np.load(empty/'resamples.npy'),np.load(G/(stage+'_resamples.npy')),equal_nan=True);assert np.array_equal(np.load(empty/'resample_plan.npy'),np.load(G/(stage+'_resample_plan.npy')))
        records.append(dict(stage=stage,every_measurement_test_label_unchanged=True,repair_metadata_only=True,all2000_draws_and_plan_exact=True,canonical_JSON=True,Markdown_bytes_identical=True,empty_directory=str(empty.relative_to(ROOT))))
    save('FINAL.json',load(P/'MAIN.json'));(P/'FINAL.md').write_text((P/'MAIN.md').read_text());save('POST_MAIN_NO_VALUE_REPAIR.json',dict(status='PASS',post_main_no_value_fixes=1,wrong_value_fixes=len(rep['wrong_value']),cohorts=records,all_numerical_values_unchanged=True));clock('post_main_metadata_checkpoint')
if __name__=='__main__':run()
