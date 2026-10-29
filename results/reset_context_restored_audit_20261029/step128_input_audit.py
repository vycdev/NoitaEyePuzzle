import json, hashlib, pathlib, datetime, time
root=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')
out=pathlib.Path(__file__).parent
start=time.monotonic()
def digest(p):
 b=p.read_bytes(); return len(b),hashlib.sha256(b).hexdigest()
def check(p, n, h, kind):
 try:
  size,sha=digest(p); return dict(path=str(p),kind=kind,bytes=size,sha256=sha,pass_check=(size==n and sha==h))
 except FileNotFoundError: return dict(path=str(p),kind=kind,missing=True,pass_check=False)
p97=root/'results/b_s2_source_sweep_20261029/PROTOCOL.json'
p112=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/reset_context_availability_20261029/PROTOCOL.json')
checks=[]
for p in (p97,p112):
 expected=p.with_name('PROTOCOL.sha256').read_text().strip().split()[0]; n,h=digest(p); checks.append(check(p,n,expected,'protocol'))
p=json.loads(p97.read_text())
for pin in p['pins']:
 path=pin['path']
 if path.startswith('scripts/') or path in ['results/b_s2_source_sweep_20261029/b_s2_sweep_worker.cjs','results/b_s2_source_sweep_20261029/b_s2_sweep_run.py']:
  checks.append(check(root/path,pin['bytes'],pin['sha256'],'production pin'))
for pin in p['source']['books']:
 checks.append(check(pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')/pin['path'],pin['bytes'],pin['sha256'],'source book'))
for folder,names in [('b_s2_source_sweep_20261029',['main_m8_B_packets.jsonl','main_m16_B_packets.jsonl','main_m8_B_jobs.json','main_m16_B_jobs.json']),('finite_m_redteam_20261029',['main_m8.jsonl','main_m16.jsonl'])]:
 d=root/'results'/folder; manifest=json.loads((d/'GENERATED_MANIFEST.json').read_text())['files']
 for name in names:
  item=next(x for x in manifest if x['path'].endswith('/'+name))
  checks.append(check(d/'generated'/name,item['bytes'],item['sha256'],'archive or job'))
res={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'seconds':time.monotonic()-start,'checks':checks,'passed':all(c['pass_check'] for c in checks)}
(out/'INPUT_AUTHENTICATION.json').write_text(json.dumps(res,indent=2)+'\n')
print(json.dumps({'passed':res['passed'],'count':len(checks),'failed':[c for c in checks if not c['pass_check']]}))
