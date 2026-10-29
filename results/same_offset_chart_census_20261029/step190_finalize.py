import json,hashlib,collections
from pathlib import Path
P=Path(__file__).resolve().parent;G=P/'generated'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
inputs=json.loads((P/'INPUTS.json').read_text())
for f in inputs['pins']:
 p=Path(f['path']);assert p.stat().st_size==f['bytes'] and sha(p)==f['sha256']
ps=list(map(json.loads,(G/'packets.jsonl').open()));hs=list(map(json.loads,(G/'detected.jsonl').open()));rows=list(map(json.loads,(G/'full_rows.jsonl').open()));assert len(ps)==len(hs)==len(rows)==384
assert all(z['H']==h['H'] and z['trial']==h['trial'] and z['_cohort']==r['cohort'] for z,h,r in zip(ps,hs,rows))
assert collections.Counter(z['_cohort'] for z in ps)=={c:64 for c in ['TB3','TB6','141','O3','Q4','TS4']}
assert sum(len(r['groups']) for r in rows)==2521 and not any(g['chart']['capped'] for r in rows for g in r['groups'])
assert len(list((G/'source_grades.jsonl').open()))==3457
files=[{'path':str(x.relative_to(P)),'bytes':x.stat().st_size,'sha256':sha(x)} for x in sorted(G.iterdir()) if x.is_file()]
(P/'GENERATED_MANIFEST.json').write_text(json.dumps({'files':files,'total_bytes':sum(x['bytes'] for x in files)},indent=2)+'\n')
codecpaths=['/Users/vycdev/code/NoitaEyePuzzle-lane2/results/two_class_deck_20261029/worker.cjs','/Users/vycdev/code/NoitaEyePuzzle-lane4/results/marathon12_20261029/worker.cjs','/Users/vycdev/code/NoitaEyePuzzle-lane4/results/tc_be3_redteam_20261029/model.py','/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon13_20261029/encoders.cjs']
(P/'FINAL_CHECKS.json').write_text(json.dumps({'status':'PASS','input_pins':'all 5 original packet files verified again','saved_vs_detector':384,'packets':384,'groups':2521,'graph_caps':0,'source_grades':3457,'codec_source_pins':[{'path':p,'sha256':sha(Path(p))} for p in codecpaths]},indent=2)+'\n')
