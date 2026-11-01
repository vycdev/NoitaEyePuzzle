"""Only formats, literal input loading and clock/checkpoint helpers are shared."""
import json,hashlib,signal,faulthandler,time
from pathlib import Path
from datetime import datetime,timezone
D=Path(__file__).resolve().parent
def utc():return datetime.now(timezone.utc).isoformat()
def entry(name):
    signal.alarm(0);faulthandler.enable();print('ENTRY813 '+name,flush=True)
def load(name):return json.loads((D/name).read_text())
def canonical(obj):return json.dumps(obj,sort_keys=True,separators=(',',':'))
def sha(data):return hashlib.sha256(data).hexdigest()
def save(name,obj):
    (D/name).write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')
def checkpoint(stage,**kw):
    with (D/'CHECKPOINTS.jsonl').open('a') as f:f.write(canonical({'stage':stage,'utc':utc(),**kw})+'\n')
def packets():return {p['id']:p for p in load('PACKETS.json')}
def render(obj):
    return '\n'.join(k+'\t'+canonical(v) for k,v in sorted(obj.items()))+'\n'
def parse(text):
    out={}
    for line in text.splitlines():
        k,v=line.split('\t',1)
        assert k not in out;out[k]=json.loads(v)
    return out
