#!/Users/vycdev/eyeloop/venv/bin/python
import datetime,hashlib,json,pathlib
ROOT=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon22_s2_late_returns_20261030')
OUT=pathlib.Path(__file__).resolve().parent
p=json.loads((ROOT/'MAIN_PROTOCOL.json').read_text())
closure=json.loads((ROOT/'INPUT_CLOSURE.json').read_text())
for x in closure['files']:
 b=pathlib.Path(x['path']).read_bytes()
 assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'],x['path']
assert len(p['trials'])==32
first=p['trials'][:16]
assert sum(t%9<3 for t in first)==8
z={'start_utc':'2026-10-30T00:19:26Z','checkpoint_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'selected_first_16':first,'balance':'8 EN / 8 FI','closure':closure,'closure_all_verified':True,'exposed_headlines':True,'scientific_draws':0,'owned_paths':['notes/MARATHON22_TC4_LF4_INDEPENDENT_REDTEAM_20261030.md','results/marathon22_tc4_lf4_independent_redteam_20261030/','notes/pending/step383_IDEAS_ROWS.md']}
(OUT/'INPUTS.json').write_text(json.dumps(z,indent=2)+'\n')
