import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common757 import *
from reduce757 import kills,paired_delta
z=load(P/'FINAL_TABLES.json');details={}
for stage in ('pilot','main'):
 rows=list(stream(G/stage/'rows.jsonl'));cell='WW_L28_B280__K0';a=[r for r in rows if r['id']==cell];b=[r for r in rows if r['id']=='BASELINE__K0'];d=kills(a,b);details[stage]=dict(kills=d,S2_median=statistics.median(r['S2'] for r in a),baseline_S2_median=statistics.median(r['S2'] for r in b),paired_S2=paired_delta(a,b,'S2'),lower_band_margin=statistics.median(r['S2'] for r in a)-45,upper_band_margin=95-statistics.median(r['S2'] for r in a))
source=list(stream(G/'source_audit.jsonl'));base_attempts={}
for s in source:
 if not s.get('status'):base_attempts[s['trial']]=s['baseline_attempts']
save('FINAL_BOUNDARY_ACCOUNTING.json',dict(status='LATE_DESCRIPTIVE',stages=details,source_audit_unique_baseline_blocks=len(base_attempts),source_baseline_structural_attempts=sum(base_attempts.values()),interpretation='The main lands exactly on inclusiveS2=45 and has marginal overshoot; pilot kill status remains frozen. Main re-evaluation is descriptive and feeds only the already-frozen finalizer overshoot condition. No post-main kill label is substituted.'))
checks=[]
for h in load(P/'INPUT_PINS.json')['files']:
 path=ROOT/h.get('copy',h['path']);assert path.stat().st_size==h['bytes'] and sha(path)==h['sha256'],str(path);checks.append(str(path.relative_to(ROOT)))
save('INPUT_PRESERVATION.json',dict(status='PASS',files=len(checks),all_original_import_pins_unchanged=True,paths=checks))
