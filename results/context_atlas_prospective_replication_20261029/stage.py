import datetime,hashlib,json,sys,time
from pathlib import Path
from study import write_stream
P=Path(__file__).parent;g=P/'generated';which=sys.argv[1];assert which in ('pilot','main')
freeze=json.loads((P/'FREEZE.json').read_text())
for x in freeze['files']:
 raw=(P/x['path']).read_bytes();assert len(raw)==x['bytes'] and hashlib.sha256(raw).hexdigest()==x['sha256'],x['path']
for x in freeze['external']:
 raw=Path(x['path']).read_bytes();assert len(raw)==x['bytes'] and hashlib.sha256(raw).hexdigest()==x['sha256']
sel=json.loads((P/'SELECTOR.json').read_text());bases=[json.loads(x) for x in (g/(which+'_source.jsonl')).read_text().splitlines()]
assert [q['trial'] for q in bases]==sel[which]
dest=g/which;dest.mkdir();start=time.monotonic();result=write_stream(bases,dest)
(P/(which.upper()+'_STAGE.json')).write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'seconds':time.monotonic()-start,'result':result},indent=2)+'\n')
