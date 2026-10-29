"""Freeze the full production dependency closure only after all pilot checks."""
import datetime,hashlib,json,pathlib
R=pathlib.Path(__file__).parent;D=R/'generated'
def read(p):return json.loads(p.read_text())
def pin(p):return dict(name=p.name,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
for name in ('DEVELOPMENT.json','FIXTURES.json','INSTRUMENT.json','STREAM_CHECK.json','STRUCTURE_CHECK.json','BARRIER.json'):
 assert read(R/name)['status']=='PASS',name
pilot=read(D/'pilot_writer.json');audit=read(D/'pilot_audit.json');replay=read(D/'pilot_replay.json')
assert pilot['count']==audit['physical_packets']==audit['independent_six_packets']==replay['packets']==64
assert pilot['sha256']==audit['sha256']
forecast=3*4*(pilot['seconds']+audit['seconds'])+1200
assert forecast<=5400,forecast
names=['core.py','detector.py','score.py','independent.py','streaming.py','validate.py','finalizer.py','pipeline.py','analysis.py','compare.py','seal_cohort.py','verify_regen.py','PROTOCOL_DRAFT.json','DEFINITIONS.md','SELECTION.json','SELECTION_AUDIT.json','KEY_DEFINITION_PINS.json']
files=[pin(R/n) for n in names]
z=dict(status='FROZEN',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=files,pilot=pilot,audit=audit,replay=replay,forecast_seconds=forecast,forecast_description='3 x four times measured pilot generator plus audit, plus 1200 seconds delivery reserve; regeneration and replay fit within multiplier')
with (R/'FROZEN.json').open('x') as f:json.dump(z,f,indent=2);f.write('\n')
print('production frozen; conservative total including reserve',round(forecast,1),'seconds')
