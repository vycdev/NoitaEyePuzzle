import json,hashlib,datetime
from pathlib import Path
O=Path(__file__).resolve().parent
files=['prepare.py','factory.cjs','schedule.py','instrument.py','rehearsal.py','report.py','pilot_jobs.json','main_jobs.json','REHEARSAL.json','freeze.py']
def pin(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
f=json.loads((O/'generated/factory/results/k0_source_s2_matched_ladder_20261030/INPUTS.json').read_text())
for x in f['paths']:
 p=Path(x['path']);b=p.read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']
for x in json.loads((O/'generated/factory/results/k0_source_s2_matched_ladder_20261030/FREEZE.json').read_text())['pins']:
 p=Path(x['path'])
 if p.name in ('INPUTS.json','source.cjs','tc109.cjs','encoders.cjs','worker.cjs'):
  b=p.read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']
obj={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'start_utc':'2026-10-30T05:58:55Z','before_pilot':True,'factory_book_allowlist':f['paths'],'factory_copy': [pin(p) for p in sorted((O/'generated/factory').rglob('*')) if p.is_file()],'task_code_and_schedule':[pin(O/x) for x in files], 'source':'unchanged worker462 SOURCE.editedSource(TB3,m16,level3,c=.015673386), TC.makeKey, BASE.key(RA12), E.key(K0); EDIT_NAMESPACE=271000000', 'control':'At each tick Fisher-Yates sample distinct uniform symbols for plaintext equality classes, SHA256 counter RNG and rejection sampling, tag 519200000+trial. All classes reassigned independently across ticks.', 'fixture':'8 groups, 36 independent physical pair records each, N8 actions 12345670 and 23415670, readers 0,4, fork 0/1 then common 0 for 64; paired random per-tick symbol permutations using Python random seed 519300000+group. Each packet is an instrument fixture and not a nine-body source.', 'gate':'all physical, semantic and sensitivity checks pass; 4000 language-stratified whole-group paired bootstrap 97.5% interval for fixture paired late-minus-early > 0; two main passes plus inference and 1200-second reserve fit 10800 seconds; no gate on NAT values.', 'bootstrap':'4000 draws, numpy PCG64 seed 519009000, within language whole-group resampling, paired arms, percentile .0125/.9875, pooled counts, retain undefined ratios', 'consumers':['instrument.py packet/records/valid/calc/compare','report.py render','rehearsal.py'], 'timing_policy':'wall UTC charged as awake on nonsleeping Mac; deadline 08:58:55Z; reserve 1200 seconds'}
(O/'FREEZE.json').write_text(json.dumps(obj,indent=2)+'\n')
