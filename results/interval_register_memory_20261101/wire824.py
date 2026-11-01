"""Wire format and accounting only; no scientific tables or encoder."""
import json,hashlib,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROWS=0
def tick():
    global ROWS
    ROWS+=1
    if ROWS>100000:raise RuntimeError('ROW_CAP')
def dump(x):return json.dumps(x,sort_keys=True,separators=(',',':'))+'\n'
def save(p,x):Path(p).write_text(dump(x))
def digest(x):return hashlib.sha256(dump(x).encode()).hexdigest()
def seal(p):
    return {f.name:{'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()} for f in sorted(Path(p).iterdir()) if f.is_file() and f.name!='SEAL.json'}
def utc():return time.strftime('%Y-%m-%d %H:%M:%S UTC',time.gmtime())
RECIPES=[[],[0],[81]*32,[40]*31,[40]*32,[40]*30+[39,40],[40]*31+[41],[0,81,0,81]]
CONTROL_WORDS=[[],[0],[1],[0,1,0,1,0],[1,1,1,1,1],[0,0,0,0,0]]
def name(x,N,naming):return (x+1)%N if naming=='rotate1' else x
