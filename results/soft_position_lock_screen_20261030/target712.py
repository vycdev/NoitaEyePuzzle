import datetime,hashlib,json,math
from pathlib import Path
from instrument712 import L,dense,sparse,score
from report712 import placement
D=Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
def consume(bodies,refs):
 assert list(map(len,bodies))==L and all(type(x)==int and 0<=x<83 for b in bodies for x in b)
 tables=[];vals=[]
 for p in range(2,13):
  a=dense(bodies,p);assert a==sparse(bodies,p);tables.append(a);vals.append(score(a))
 zs=[v[1] for v in vals];t=max(v for v in zs if v is not None)
 return {'tables':tables,'X':[v[0] for v in vals],'Z':zs,'df':[v[2] for v in vals],'T':t,'max_periods':[p+2 for p,z in enumerate(zs) if z==t],'placements':placement({'T':t},refs)}
def main():
 freeze=json.loads((D/'REFERENCE_FREEZE.json').read_text())
 for p,h in freeze['pins'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
 refs=[json.loads(x) for x in (G/'reference_values.jsonl').open()];assert len(refs)==12288
 declaration={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'maximum_raw_opens':1,'raw_path':'data/derived/messages.json','prior':'Public prior includes no adjacent doubles, common openings, hard-parity exclusion/U82, published card and repeat-map constants, and the modulo-four passage-offset test. This is a predeclared observable on already exposed messages, not a blind discovery.','no_raw_hash':True}
 with (D/'EYE_STARTED.json').open('x') as f:json.dump(declaration,f,indent=2)
 try:
  with (ROOT/'data/derived/messages.json').open() as f:raw=json.load(f)
  names=('east1','west1','east2','west2','east3','west3','east4','west4','east5');assert all(n in raw['messages'] for n in names)
  bodies=[raw['messages'][n]['values'][1:] for n in names];del raw
  out=consume(bodies,refs);del bodies
  with (D/'EYE_RECEIPT.json').open('x') as f:json.dump(out,f,indent=2,allow_nan=False);f.write('\n')
 except Exception as e:
  (D/'FAILED_TARGET_CONSUMER.json').write_text(json.dumps({'error':repr(e),'raw_access_may_have_occurred':True,'do_not_retry':True})+'\n');raise
if __name__=='__main__':main()
