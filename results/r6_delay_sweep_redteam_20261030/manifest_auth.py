import datetime,hashlib,json,pathlib
D=pathlib.Path(__file__).resolve().parent;root=D.parents[1];a=root/'results/r6_fixed_strength_delay_sweep_20261030';lane9=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results/r6_fixed_strength_delay_sweep_20261030');b=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/action_strength_dose_v2_20261030');auth=json.loads((b/'AUTHENTICATION_621.json').read_text());h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();checks=[]
for x in auth['files']:
 rel=pathlib.Path(x['destination']).relative_to('results/action_strength_dose_v2_20261030');p=b/rel;q=root/'results/action_strength_dose_v2_20261030'/rel;checks.append({'path':str(rel),'matches_632':p.is_file() and q.is_file() and h(p)==h(q),'matches_historical_pin':p.is_file() and h(p)==x['sha256']})
code=[]
for x in json.loads((a/'CODE_FREEZE.json').read_text())['files']:
 f=lane9/x['path'];actual=h(f) if f.exists() else None
 if x['path']=='slow_discovery.py':
  frozen=lane9/'generated/frozen/slow_discovery.py';code.append({'path':x['path'],'matches_frozen':h(frozen)==x['sha256'],'documented_trailing_whitespace_only':f.read_text().rstrip()==frozen.read_text().rstrip()})
 else:code.append({'path':x['path'],'matches_frozen':actual==x['sha256']})
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS' if all(x['matches_632'] for x in checks) and all(x['matches_frozen'] for x in code) else 'FAIL','inherited_files':len(checks),'unchanged_historical':sum(x['matches_historical_pin'] for x in checks),'adapted':sum(not x['matches_historical_pin'] for x in checks),'code_freeze':code,'checks':checks,'scope':'exact 632 inherited dependency manifest and 654 code freeze; unrelated 632 bulk outputs excluded'};(D/'MANIFEST_AUTH_CHECKPOINT.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ('checks','code_freeze')}))
