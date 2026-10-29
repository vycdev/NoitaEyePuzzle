"""Create task-local provider copies; not part of production execution."""
import json,re,time,datetime
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parents[1];old=R/'results/copy_fraction_estimator_20261029'
a=json.loads((old/'ACCESS.json').read_text())
a['read_exact'] += ['/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/GENERATED_MANIFEST.json',str(old/'generated/precheck_packets.jsonl')]
a['read_exact']=sorted(set(a['read_exact']))
a['write_owned']=[str(O),str(R/'notes/COPY_GRAPH_SOURCE_TRANSFER_20261029.md'),str(R/'notes/pending/step241_IDEAS_ROWS.md')]
a['forbidden']='All Eye arrays/derived caches, scratch, step237 outputs; no other clone writes.'
(O/'ACCESS.json').write_text(json.dumps(a,indent=2)+'\n')
s=(old/'worker224.cjs').read_text();s=s[:s.index('function precheck()')]
s=s.replace("const Det=require('./detector224.cjs');", "const Det=require('./detector241.cjs');")
s=s.replace('[224000000,...tags]','[241000000,...tags]')
# Retain sources and physical-law providers only. New packet/graph path is separate.
s=s[:s.index('function graph(')]
s += '\nmodule.exports={Q,R,Books,Hist,sha,eq,assert,tree,rng,shuffle,ids,edited,copyPlan,tcKey,otherKey,encode,scatterDecode,library};\n'
(O/'provider241.cjs').write_text(s)
d=(old/'detector224.cjs').read_text().replace('copy_fraction_estimator_20261029','copy_graph_source_transfer_20261029')
(O/'detector241.cjs').write_text(d)
(O/'START.json').write_text(json.dumps({'utc':'2026-10-29T18:19:54+00:00','monotonic_reference':time.monotonic(),'monotonic_reference_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'budget_seconds':12600,'namespace':241000000,'one_worker':True},indent=2)+'\n')
(O/'EXPOSURE.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'event':'An overbroad exact-note sed read exposed step224 numerical tables before new-output seal. No step237 access.','consequence':'Cannot claim compliance with delayed historical-numerical exposure or blinding to step224. Requested source design, quotas and rules remain unchanged; no result-driven tuning permitted.','readable_eye_text':False},indent=2)+'\n')
