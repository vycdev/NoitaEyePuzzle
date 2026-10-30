import hashlib,json,pathlib,datetime,subprocess
root=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')
a=json.load(open('results/r63_held_out_card_20261030/AUTHENTICATION.json'))
res=[]
for kind in ('code','generated'):
 for v in a[kind]:
  p=root/v['path']; h=hashlib.sha256()
  if p.is_file():
   with p.open('rb') as f:
    for block in iter(lambda:f.read(1048576),b''):h.update(block)
  res.append({'path':v['path'],'kind':kind,'expected':v['sha256'],'actual':h.hexdigest() if p.is_file() else None,'size':p.stat().st_size if p.is_file() else None,'ok':p.is_file() and p.stat().st_size==v['bytes'] and h.hexdigest()==v['sha256']})
m=json.load(open('results/r63_held_out_card_20261030/GENERATED_MANIFEST.json'))
for v in m['files']:
 if v['path'] in ['results/r63_held_out_card_20261030/generated/main/'+x for x in ('jobs.json','rows.jsonl','packets.jsonl')]:
  p=root/v['path']; h=hashlib.sha256()
  with p.open('rb') as f:
   for block in iter(lambda:f.read(1048576),b''):h.update(block)
  res.append({'path':v['path'],'kind':'644 main','expected':v['sha256'],'actual':h.hexdigest(),'size':p.stat().st_size,'ok':p.stat().st_size==v['bytes'] and h.hexdigest()==v['sha256']})
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'closure_commit':a['commit'],'status':'PASS' if all(x['ok'] for x in res) else 'FAIL','files':res}
pathlib.Path('results/r63_english_outlier_leverage_redteam_20261030/AUTH.json').write_text(json.dumps(out,indent=2)+'\n')
print(out['status'],len(res),[x['path'] for x in res if not x['ok']])
