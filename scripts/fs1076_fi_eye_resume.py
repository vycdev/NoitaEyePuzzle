"""Repair only a missing detector binding before a gated Finnish Eye null call."""
import sys
sys.dont_write_bytecode=True
import fs1076_finnish as f
from fs1076_nulls import independent_detect
f.independent_detect=independent_detect
p=f.R/'EYE_ACCESS1076.json'
if p.exists():
 old=f.read(p);assert old['parent_calls']==0 and old['status']=='NULL_PREPARATION';assert not(f.R/'NULLS1076.json').exists()
 calls=[f.json.loads(s)for s in(f.G/'calls.jsonl').read_text().splitlines()];assert not any(z['label'].startswith('finnish_eye_'+f.CHART+'_')for z in calls)
 saved=f.R/'EYE_ACCESS_INITIAL_ATTEMPT1076.json';assert not saved.exists();f.shutil.copyfile(p,saved)
 f.write(f.R/'EYE_HELPER_REPAIR1076.json',dict(status='MISSING_IMPORT_BINDING_REPAIRED',original_access=f.pin(saved),original_access_parent_calls=0,prior_null_calls=0,prior_parent_calls=0,raw_reads=old['raw_reads'],helper=f.pin(__file__),repair='Bind the unchanged independent detector from fs1076_nulls into the frozen Finnish helper namespace. No native solver,selector,model,input,budget,success rule or previous result changes. Preserve the exact initial access bytes,then reset only its zero-call entry marker to permit the original null routine to start.'))
 p.unlink()
f.eye_nulls()
