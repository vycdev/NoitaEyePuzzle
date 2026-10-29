#!/usr/bin/env python3
"""Frozen, sequential complete census and clean replay. No historical answers read."""
import datetime,hashlib,json,os,subprocess,sys,time
from pathlib import Path
from finalize import strict,compare,keys_equal,sample_set
H=Path(__file__).resolve().parent; G=H/'generated'; G.mkdir(exist_ok=True)
start=datetime.datetime.fromisoformat('2026-10-29T19:28:35+00:00');monotonic0=time.monotonic()-(datetime.datetime.now(datetime.timezone.utc)-start).total_seconds()
end=monotonic0+10800-1500
E=os.environ.copy();E.update(TMPDIR=str(G/'tmp'),PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def checkpoint(stage,extra=None):
 row={'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'awake_seconds':round(time.monotonic()-monotonic0,3),'details':extra or {}}
 with (H/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
 print(json.dumps(row),flush=True)
def run(args,stage):
 left=end-time.monotonic()
 if left<=0:raise TimeoutError('delivery reserve reached before '+stage)
 t=time.monotonic();p=subprocess.run([str(x) for x in args],env=E,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=left)
 if p.returncode:raise RuntimeError(stage+': '+p.stdout+p.stderr)
 checkpoint(stage,{'seconds':round(time.monotonic()-t,3),'stdout':p.stdout.strip(),'stderr':p.stderr.strip()})
P=sys.executable; idx=list(range(0,64,8));inputs=json.loads((G/'ciphertexts.json').read_text());named=json.loads((G/'named_ciphertexts.json').read_text());sample_set([x['index'] for x in inputs],idx)
for x in inputs:
 path=G/f"case{x['tag']}.input";path.write_text('7\n'+''.join(str(len(r))+' '+' '.join(map(str,r))+'\n' for r in x['ciphertext']))
# Pilot extrapolation is intentionally conservative: two times N5 measured wall rate scaled by 1281,
# plus twice the combined 18.2+1.1+5.7 second N7 pilot for eight packets, plus validation allowance.
forecast=2*(0.74*(7225344/5640)+8*(18.2+1.1+5.7))+600
if time.monotonic()+forecast>=end:raise RuntimeError('forecast exceeds compute allowance')
code=['prepare.py','export_named.py','checks.py','enumerate.cpp','prefix.cpp','prefix_aggregate.py','source.py','analyze.py','vector_check.py','finalize.py','compare_historical.py','run_main.py']
freeze={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'inputs':{str(x['tag']):digest(G/f"case{x['tag']}.input") for x in inputs},'named_ciphertexts_sha256':digest(G/'named_ciphertexts.json'),'code':{x:digest(H/x) for x in code},'indices':idx,'forecast_seconds_double_plus_validation':forecast,'cutoff_utc':'2026-10-29T22:03:35Z','source':'N7 TC actual source, 52 x 9; 2/3 motif; exact BE sum','comparison':'exact integer and fraction; float tolerance 1e-10','ball':'legal radius 9 lower; radius 18 upper; straddle UNKNOWN','case_limit':'all eight or INCOMPLETE'}
(H/'FREEZE.json').write_text(json.dumps(freeze,indent=2,sort_keys=True)+'\n');checkpoint('freeze',{'forecast_seconds':forecast})
try:
 run([G/'prefix',7,G/'prefix7.tsv'],'prefix_census')
 run([P,H/'prefix_aggregate.py',7,G/'prefix7.tsv',G/'prefix7.json'],'prefix_aggregation')
 for x in inputs:
  tag=x['tag']; path=G/f'case{tag}.input';keys=G/f'case{tag}.keys';out=G/f'case{tag}.json'
  run([G/'enumerate',path,keys],f'enumeration_{tag}')
  run([P,H/'analyze.py',path,keys,out],f'posterior_{tag}')
 # Clean exact reaggregation and complete key-stream recount.
 run([P,H/'prefix_aggregate.py',7,G/'prefix7.tsv',G/'prefix7.replay.json'],'prefix_reaggregation')
 compare(strict((G/'prefix7.json').read_text()),strict((G/'prefix7.replay.json').read_text()))
 for x in inputs:
  tag=x['tag'];path=G/f'case{tag}.input';keys=G/f'case{tag}.keys';fresh=G/f'case{tag}.replay.keys';out=G/f'case{tag}.json';replay=G/f'case{tag}.replay.json'
  run([G/'enumerate',path,fresh],f'key_recount_{tag}')
  keys_equal(keys.read_text(),fresh.read_text())
  run([P,H/'analyze.py',path,fresh,replay],f'posterior_reaggregation_{tag}')
  compare(strict(out.read_text()),strict(replay.read_text()))
 # Original named ciphertext re-encryption for each chosen center.
 for x,y in zip(inputs,named):
  assert x['tag']==y['tag'];out=strict((G/f"case{x['tag']}.json").read_text());text=out['center'];read,shuffle,pairs=out['proofs'][text];R=list(map(int,read));S=list(map(int,shuffle));swaps=[tuple(map(int,pairs[i:i+2])) for i in range(0,6,2)]
  mapping={};z=0
  for row in x['ciphertext']:
   d=list(range(7))
   for c in row:
    a=next(a for a in range(3) if d[R[a]]==c)
    if a not in mapping:mapping[a]=len(mapping)
    assert mapping[a]==int(text[z]);z+=1
    T=list(range(7));i,j=swaps[a];T[i],T[j]=T[j],T[i];U=[S[T[j]] for j in range(7)];d=[d[v] for v in U]
  inv={v:k for k,v in mapping.items()};z=0;lab=y['canonical_to_named']
  for row in y['ciphertext']:
   deck=lab.copy()
   for c in row:
    a=inv[int(text[z])];z+=1;assert deck[R[a]]==c
    T=list(range(7));i,j=swaps[a];T[i],T[j]=T[j],T[i];U=[S[T[j]] for j in range(7)];new=[None]*7
    for old in range(7):new[U.index(old)]=deck[old]
    deck=new
  assert z==468
 checkpoint('original_named_ciphertext_certificates',{'count':8})
 files=[G/'prefix7.tsv',G/'prefix7.json']+[G/f"case{x['tag']}.{ext}" for x in inputs for ext in ('input','keys','json')]
 seal={'status':'COMPLETE','files':{str(p.relative_to(H)):{'bytes':p.stat().st_size,'sha256':digest(p)} for p in files},'freeze_sha256':digest(H/'FREEZE.json')}
 (H/'OUTPUT_SEAL.json').write_text(json.dumps(seal,indent=2,sort_keys=True)+'\n');checkpoint('sealed',{'outputs':len(files)})
except Exception as exc:
 (H/'INCOMPLETE.json').write_text(json.dumps({'status':'INCOMPLETE','error':repr(exc)},indent=2)+'\n');checkpoint('INCOMPLETE',{'error':repr(exc)});raise
