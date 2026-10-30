import datetime,json,sys,time
from pathlib import Path
from rebuild457 import score_case
from pipeline457 import sha
p=Path(__file__).resolve().parent/'generated';e=json.loads((p/'export.json').read_text());m=json.loads((p/'model.json').read_text())
results=[];start=time.monotonic()
for c in e['cases']:
 s=time.monotonic();o=score_case(c['packet'],c['rows'],m);results.append({'tag':c['packet']['tag'],**o})
 print(json.dumps({'tag':c['packet']['tag'],'classes':len(c['rows']),'seconds':time.monotonic()-s,'elapsed':time.monotonic()-start,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}),flush=True)
output={'input_sha256':sha(e),'model_sha256':sha(m),'cases':results}
(p/'scores.json').write_text(json.dumps(output,separators=(',',':'))+'\n')
(p/'scores.seal.json').write_text(json.dumps({'sha256':sha(output),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2)+'\n')
