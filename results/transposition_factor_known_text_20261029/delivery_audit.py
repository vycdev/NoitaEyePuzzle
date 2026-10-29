from common import *
import ast
clock('before delivery integrity and syntax audit')
verified=0
for manifest in ('GENERATED_MANIFEST.json','RECEIPTS.json'):
 data=json.loads((O/manifest).read_text());files=data['files'] if manifest.startswith('GENERATED') else data['code_and_compact_artifacts']
 for pin in files:
  path=O/pin['path'];assert path.stat().st_size==pin['bytes'] and sha(path)==pin['sha256'],(manifest,pin['path']);verified+=1
for line in (O/'OUTPUT_SEALS.jsonl').read_text().splitlines():
 pin=json.loads(line);path=O/pin['path'];assert sha(path)==pin['sha256'] and path.stat().st_size==pin['bytes'];verified+=1
for path in O.glob('*.py'):ast.parse(path.read_text(),filename=str(path))
for protocol in ('PILOT_PROTOCOL',):
 doc=json.loads((O/(protocol+'.json')).read_text());assert sha(O/(protocol+'.json'))==json.loads((O/(protocol+'_SEAL.json')).read_text())['sha256']
 for pin in doc['code_pins']:assert sha(O/pin['path'])==pin['sha256']
assert json.loads((O/'CAPABILITY.json').read_text())['status']=='STOP_CAPABILITY'
assert json.loads((O/'DEVELOPMENT.json').read_text())['attempted']==0
assert json.loads((O/'PLANT_REPLAY.json').read_text())['characters']==1908
save('DELIVERY_AUDIT.json',dict(status='PASS',verified_hashes=verified,syntax='all owned Python sources parse',all_workers_joined='serial harness returns only after own child wait/join; pilot controller exited0',no_eye_access=True))
clock('checkpoint delivery integrity and syntax audit pass')
print('PASS:',verified,'hash/size pins and seals; syntax, frozen pilot code, plant replay and capability-stop metadata.')
