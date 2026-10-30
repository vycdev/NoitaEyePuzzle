import hashlib,json,pathlib,datetime
root=pathlib.Path(__file__).resolve().parents[2]; dest=pathlib.Path(__file__).resolve().parent; original=root/'results/action_strength_dose_v2_20261030'
pins=json.loads((original/'AUTHENTICATION_PUBLIC_FIXTURE.json').read_text())['files']; checks=[]
for p in pins:
 name=pathlib.Path(p['destination']).relative_to('results/action_strength_dose_v2_20261030/generated'); f=dest/'generated'/name
 h=hashlib.sha256(f.read_bytes()).hexdigest(); checks.append(dict(path=str(name),sha256=h,bytes=f.stat().st_size,match=h==p['sha256'] and f.stat().st_size==p['bytes']))
files=['worker621.cjs','reused611/machines599.cjs','reused611/constructions599.cjs']
for n in files:
 a=(original/n).read_bytes();b=(dest/'generated'/n).read_bytes();checks.append(dict(path=n,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),match=a==b))
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS' if all(x['match'] for x in checks) else 'FAILED_CONTROL','checks':checks,'scope':'632 copied generator/codec and public/fixture pins; 632 prior 621 authentication receipt retained, not independently establishing all 84 historical source pins'}
(dest/'AUTH.json').write_text(json.dumps(out,indent=2)+'\n');print(out['status'])
