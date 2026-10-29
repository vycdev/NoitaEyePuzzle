import json,hashlib,datetime,collections
from pathlib import Path
from pipeline import compare_mock
from census_rehearsal import census,read_verify
from redteam import write
P=Path(__file__).resolve().parent
train=[[i,255-i,i,1-i/255] for i in range(256)];base=[128,127,128,.5];cal=[base[:] for _ in range(256)]
controls={'large':[(str(i),'en',[1e9,-1e9,1e9,-1e9]) for i in range(32)],'same':[(str(i),'fi',base[:]) for i in range(32)]};o=census(train,cal,controls);path=P/'generated'/'control_reader.json';write(path,o);st,stats=read_verify(path,train,cal,controls)
checks={'second_reader_controls':st=='COMPLETE' and stats['large']['en_detected']==32 and stats['same'].get('fi_detected',0)==0,'mock_match':compare_mock({'n':2},{'n':2})=='MATCH','mock_disagreement':compare_mock({'n':2},{'n':3})=='DISAGREEMENT','mock_absent':compare_mock(None,{'n':2})=='UNVERIFIABLE','identity_check':(P/'IDENTITY_CHECK.json').exists(),'writer_pilot':json.loads((P/'generated/pilot/validation.json').read_text())['second_reader_status']=='COMPLETE'}
for f,k in [('PREPARATION.json','all_pass'),('FULL_REHEARSAL.json','all_pass')]:checks[f]=json.loads((P/f).read_text())[k]
assert all(checks.values())
files=['pin.py','identity_check.py','redteam.py','census_rehearsal.py','independent_reader.py','pipeline.py','barrier.py','PILOT_IDENTITIES.json','INPUT_CLOSURE.json','IDENTITY_CHECK.json']
pins={f:hashlib.sha256((P/f).read_bytes()).hexdigest() for f in files}
write(P/'BARRIER.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checks':checks,'frozen_sha256':pins,'budget':'3 hours awake from 2026-10-29T18:25:55Z; one worker; no main/Eye scoring','pilot_seconds':json.loads((P/'generated/pilot/validation.json').read_text())['elapsed_seconds']})
print('Barrier passed')
