import faulthandler
faulthandler.enable()
print('ENTRY step806 prepare',flush=True)
import hashlib,json,time
from pathlib import Path
import boundary
D=Path(__file__).resolve().parent
H=D.parent/'delayed_rung_reissue_20261101'
pins=json.loads((H/'INPUT_PINS.json').read_text())
rel=json.loads((H/'RELOCATION.json').read_text())
entry=next(x for x in rel if x['destination']=='source_model795.py')
pin=next(x for x in pins if x['path']==entry['source'])
raw=(H/'source_model795.py').read_bytes()
digest=hashlib.sha256(raw).hexdigest()
assert digest==pin['sha256']==entry['source_sha256']==entry['copy_sha256'] and len(raw)==pin['bytes']
text=boundary.extract(str(H/'source_model795.py'),['params','lcp','tree','source'])
(D/'generated'/'generator_extract.py').write_text(text+'\n')
scope={};exec(compile(text,'<allowed generator definitions>','exec'),scope)
import support806 as own
counts=[]
for n,a in ((6,3),(11,3),(11,4),(18,4)):
    p=scope['params'](n,a)
    counts.append({'n':n,'a':a,'params':p,'legal':own.geometry(p),'full_candidates':sum(1 for _ in own.candidates(p)),'minimum_candidates':sum(1 for _ in own.candidates(p,True))})
receipt={'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'generator_sha256':digest,'pin_verified':True,'denials':boundary.denial_controls(),'domains':counts,'historical_top_level_executed':False}
(D/'PREPARATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
