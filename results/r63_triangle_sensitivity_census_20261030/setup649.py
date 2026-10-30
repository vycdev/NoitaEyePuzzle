import pathlib,json,hashlib,shutil
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];src=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle');auth=json.loads((ROOT/'results/action_strength_dose_v2_20261030/AUTHENTICATION_PUBLIC_FIXTURE.json').read_text())
for x in auth['files']:
 if '/generated/public/' not in x['destination']:continue
 rel=x['destination'].split('/generated/public/')[1];f=src/x['destination'];out=D/'generated/public'/rel;out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,out);assert out.stat().st_size==x['bytes'] and hashlib.sha256(out.read_bytes()).hexdigest()==x['sha256']
G=D/'generated';G.mkdir(parents=True,exist_ok=True)
for name,jobs in [('cert_jobs.json',[('K0',632300004)]),('extra_jobs.json',[('K0',632300000),('QT_TC6_3',632300005)])]:
 (G/name).write_text(json.dumps([{'id':a,'stage':'confirmation','trial':t} for a,t in jobs])+'\n')
