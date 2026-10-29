import hashlib,json,pathlib,datetime
p=pathlib.Path('results/static_bias_redteam_completion_20261029')
a=json.loads(pathlib.Path('results/static_bias_redteam_20261029/ALLOWLIST.json').read_text())
r=[]
for x in a:
 f=pathlib.Path(x['path']); b=f.read_bytes(); r.append({'path':str(f),'expected':x['sha256'],'actual':hashlib.sha256(b).hexdigest(),'bytes':len(b),'match':len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']})
(p/'AUTHENTICATION.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'rows':r,'pass':all(x['match'] for x in r)},indent=2)+'\n')
print(len(r),sum(x['match'] for x in r))
