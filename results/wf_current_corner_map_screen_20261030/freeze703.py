import json,hashlib,pathlib,datetime
D=pathlib.Path(__file__).resolve().parent;G=D/'generated'; files=[]
for p in [D/'PROTOCOL.json',D/'ALLOCATION.json',D/'worker703.cjs',D/'counters703.py',D/'physical703.py',D/'report703.py',D/'rebuild703.py',D/'controls703.py',D/'instruments703.py',D/'pilot703.py',D/'pilot_audit703.py',D/'literal703.py',D/'audit703.py',D/'main703.py',D/'VALIDATION_ALLOCATION.json']+sorted(x for x in (G/'closure').rglob('*') if x.is_file())+sorted(x for x in (G/'public').rglob('*') if x.is_file())+[G/'injected397_packets.jsonl']:
 b=p.read_bytes();files.append({'path':str(p.relative_to(D)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
(D/'FREEZE.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'stage':'before pilot; no main scored','files':files},indent=2)+'\n')
