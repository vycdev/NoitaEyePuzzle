"""Hash selected stage bytes; call before opening historical scientific outputs."""
import datetime,hashlib,json,pathlib,sys
out=pathlib.Path(sys.argv[1]);files=[]
for name in ('measurements.jsonl','summary.json','report.md'):
 b=(out/name).read_bytes();files.append({'path':str(out/name),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
print(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'before_historical_comparison':True,'files':files},indent=2))
