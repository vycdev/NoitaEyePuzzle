import hashlib,json,pathlib,time,datetime
P=pathlib.Path(__file__).resolve().parent; root=P.parent.parent
files=['PROTOCOL.json','worker.cjs','factory.cjs','detector.cjs','block_null.cjs','validate.cjs','detect_one.cjs','floors.py','analysis.py','fixtures.py','boundaries.cjs','faults.cjs','isolated_faults.cjs','benchmark.py','rehearse.py','freeze.py']
inputs=json.loads((root/'results/lf4_layout_sensitivity_20261029/INPUTS.json').read_text()); actual=[]
for x in inputs:
 path=pathlib.Path(x['path']); rel=path.relative_to(pathlib.Path('/Users/vycdev/code')/path.parts[4]); local=root/rel
 data=local.read_bytes(); assert len(data)==x['bytes'] and hashlib.sha256(data).hexdigest()==x['sha256'],str(local)
 actual.append({'path':str(rel),'bytes':len(data),'sha256':x['sha256']})
(P/'INPUTS.json').write_text(json.dumps(actual,indent=2)+'\n')
files+=['INPUTS.json','TIMING.json','FIXTURES.json','BOUNDARIES.json','FAULTS.json','ISOLATED_FAULTS.json']
(P/'FREEZE.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':{f:hashlib.sha256((P/f).read_bytes()).hexdigest() for f in files}},indent=2)+'\n')
